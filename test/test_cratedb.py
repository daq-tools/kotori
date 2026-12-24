# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import pytest
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.cratedb import CrateDBAdapter
from kotori.util.common import quote_sql_identifier


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_cratedb_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        if data is None:
            raise error
        return True

    adapter.write_single = write_single
    readings = [{'temperature': 21.42}, None, {'temperature': 42.84}]

    with pytest.raises(type(error), match=str(error)):
        adapter.write(None, readings)

    assert attempted == readings


def test_cratedb_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        raise RequestsConnectionError('Connection failed')

    adapter.write_single = write_single

    with pytest.raises(RequestsConnectionError):
        adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}])

    assert attempted == [{'temperature': 21.42}]


@pytest.mark.parametrize('timestamp, precision, microsecond', [
    (1583810982, 's', 0),
    (1583810982123, 'ms', 123000),
    (1583810982123456, 'u', 123000),
    (1583810982123456789, 'n', 123000),
])
def test_cratedb_normalize_epoch_timestamp(timestamp, precision, microsecond):
    """
    Verify numeric epoch timestamps are converted to UTC with the correct precision.
    """
    assert CrateDBAdapter.normalize_timestamp(timestamp, precision) == \
        datetime(2020, 3, 10, 3, 29, 42, microsecond, tzinfo=timezone.utc)


def test_cratedb_normalize_timestamp_preserves_datetime():
    """
    Verify parsed datetime timestamps pass through unchanged.
    """
    timestamp = datetime(2020, 3, 10, 2, 38, 37, 937059, tzinfo=timezone.utc)
    assert CrateDBAdapter.normalize_timestamp(timestamp, 'n') is timestamp


def test_quote_sql_identifier():
    """
    Verify SQL identifiers are validated and quoted safely.
    """
    assert quote_sql_identifier('foo-bar_1') == '"foo-bar_1"'
    with pytest.raises(ValueError):
        quote_sql_identifier('foo"bar')
    with pytest.raises(ValueError):
        quote_sql_identifier('foo bar')


def test_cratedb_tablename_quotes_identifiers():
    """
    Verify CrateDB table names are quoted safely.
    """
    from munch import Munch

    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
    meta = Munch(database='my-schema', measurement='tab_le')
    assert adapter.get_tablename(meta) == '"my-schema"."tab_le"'


def test_cratedb_query_quotes_identifiers():
    """
    Verify CrateDB query expressions quote schema and table identifiers safely.
    """
    from munch import Munch

    from kotori.io.protocol.cratedb import QueryTransformer

    data = Munch(database='mqttkit-2_itest', measurement='foo_bar')
    expression = QueryTransformer.transform(data)['expression']
    assert 'FROM "mqttkit-2_itest"."foo_bar"' in expression
    with pytest.raises(ValueError):
        QueryTransformer.transform(Munch(database='x', measurement='foo;bar'))


@pytest.mark.parametrize('extra_config, expected_port', [
    ({}, 5432),
    ({'postgres_port': '15432'}, 15432),
])
def test_grafana_cratedb_uses_postgres_port(extra_config, expected_port):
    """
    Verify Grafana uses the PostgreSQL port setting instead of the HTTP port.
    """
    from munch import Munch

    from kotori.daq.graphing.grafana.manager import GrafanaManager
    from kotori.daq.model import TimeseriesDatabaseType

    created = {}

    class FakeGrafanaApi:
        def create_datasource(self, name, payload):
            created['name'] = name
            created['payload'] = payload

    manager = GrafanaManager.__new__(GrafanaManager)
    manager.config = Munch(cratedb=Munch(
        host='cratedb',
        port='4200',
        username='crate',
        password='secret',
        **extra_config,
    ))
    manager.dbtype = TimeseriesDatabaseType.CRATEDB
    manager.grafana_api = FakeGrafanaApi()

    assert manager.create_datasource(Munch(database='schema')) == 'schema'
    assert created['payload']['url'] == f'cratedb:{expected_port}'
