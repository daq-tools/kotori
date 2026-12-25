# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import pytest
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.cratedb import CrateDBAdapter
from kotori.util.common import quote_sql_identifier


def test_cratedb_adapter_configures_timeout(monkeypatch):
    """
    Verify CrateDB connection construction uses a bounded timeout.
    """
    captured = {}

    def fake_connect(host_uri, **kwargs):
        captured['host_uri'] = host_uri
        captured['kwargs'] = kwargs
        return object()

    monkeypatch.setattr('kotori.daq.storage.cratedb.client.connect', fake_connect)
    CrateDBAdapter(settings={'host': 'localhost', 'port': '4200'})
    assert captured['kwargs']['timeout'] == 10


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
    assert created['payload']['secureJsonData']['password'] == 'secret'
    assert 'password' not in created['payload']


@pytest.mark.parametrize('message', [
    "SchemaUnknownException[Schema 's' unknown]",
    "RelationUnknown[Relation 's.t' unknown]",
])
def test_cratedb_query_missing_table_returns_empty(message):
    """
    Verify missing tables are treated as empty query results.
    """
    from crate.client.exceptions import ProgrammingError
    from munch import Munch

    adapter = CrateDBAdapter.__new__(CrateDBAdapter)

    def execute(expression):
        raise ProgrammingError(message)

    adapter.execute = execute
    tdata = Munch(database='s', measurement='t')
    assert list(adapter.query('SELECT * FROM s.t', tdata=tdata)) == []


def test_cratedb_write_creates_table_on_relation_unknown():
    """
    Verify writes create a missing table when the schema already exists.
    """
    from crate.client.exceptions import ProgrammingError
    from munch import Munch

    adapter = CrateDBAdapter.__new__(CrateDBAdapter)
    calls = []

    def write_chunk(meta, chunk):
        if not calls:
            calls.append('write')
            raise ProgrammingError("RelationUnknown[Relation 's.t' unknown]")
        calls.append('retry')
        return True

    def create_table(tablename):
        calls.append(('create', tablename))

    adapter.write_chunk = write_chunk
    adapter.create_table = create_table
    meta = Munch(database='s', measurement='t')
    assert adapter.write_single(meta, {'temperature': 42.84}) is True
    assert calls == ['write', ('create', '"s"."t"'), 'retry']


def test_get_database_type():
    """
    Verify database type selection is consistent for settings and target schemes.
    """
    from kotori.daq.model import TimeseriesDatabaseType, get_database_type

    assert get_database_type({}) is None
    assert get_database_type({'influxdb': {}}) is TimeseriesDatabaseType.INFLUXDB1
    assert get_database_type({'cratedb': {}}) is TimeseriesDatabaseType.CRATEDB
    assert get_database_type({'influxdb': {}, 'cratedb': {}}) is TimeseriesDatabaseType.INFLUXDB1
    assert get_database_type({'influxdb': {}, 'cratedb': {}}, scheme='cratedb') is TimeseriesDatabaseType.CRATEDB
    assert get_database_type({'influxdb': {}}, scheme='cratedb') is None


def test_dataframe_query_uses_target_scheme(monkeypatch):
    """
    Verify export queries select the adapter matching the target scheme.
    """
    from munch import Munch

    import kotori.daq.storage.cratedb
    import kotori.daq.storage.influx
    from kotori.io.export.database import DataFrameQuery

    created = []

    class FakeAdapter:
        def __init__(self, **kwargs):
            created.append(kwargs)

        def query(self, *args, **kwargs):
            return []

    monkeypatch.setattr(kotori.daq.storage.cratedb, 'CrateDBAdapter', FakeAdapter)
    monkeypatch.setattr(kotori.daq.storage.influx, 'InfluxDBAdapter', FakeAdapter)
    settings = {'influxdb': {'host': 'influx'}, 'cratedb': {'host': 'crate'}}
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='db', expression='SELECT * FROM db.table'),
    )

    DataFrameQuery(settings=settings, bucket=bucket, scheme='cratedb').query()
    assert created == [{'settings': {'host': 'crate'}}]


def test_grafana_cratedb_target_quotes_alias():
    """
    Verify CrateDB Grafana targets quote aliases and escape SQL literals.
    """
    import json

    from munch import Munch

    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.CRATEDB,
        database_name='my-schema',
        measurement_sensors='tab',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    target = dashboard.get_target(panel=Munch(), measurement='tab', fieldname="Sonoff'SC.AirQuality")
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['rawSql'] == (
        "SELECT $__timeGroupAlias(time, $__interval), "
        "MEAN(fields['Sonoff''SC.AirQuality']) AS \"Sonoff'SC.AirQuality\" "
        'FROM "my-schema"."tab" WHERE $__timeFilter(time) GROUP BY 1 ORDER BY 1'
    )


def test_grafana_influxdb_target_allows_non_sql_identifiers():
    """
    Verify InfluxDB dashboard targets do not validate database names as SQL identifiers.
    """
    import json

    from munch import Munch

    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB1,
        database_name='my database',
        measurement_sensors='sensor readings',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    target = dashboard.get_target(panel=Munch(), measurement='sensor readings', fieldname='temperature')
    assert 'table' not in target
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['measurement'] == 'sensor readings'


def test_grafana_cratedb_target_encodes_alias_json():
    """
    Verify CrateDB Grafana targets JSON-encode aliases with quotes and backslashes.
    """
    import json

    from munch import Munch

    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.CRATEDB,
        database_name='schema',
        measurement_sensors='tab',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    fieldname = 'sensor"A\\B'
    target = dashboard.get_target(panel=Munch(), measurement='tab', fieldname=fieldname)
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['alias'] == fieldname


def test_grafana_api_redacts_datasource_credentials():
    """
    Verify datasource logging redacts top-level and secure credentials.
    """
    from kotori.daq.graphing.grafana.api import redact_datasource_data

    data = {
        'name': 'test',
        'password': 'secret',
        'secureJsonData': {'password': 'secure-secret'},
    }
    redacted = redact_datasource_data(data)
    assert redacted['password'] == '***'
    assert redacted['secureJsonData']['password'] == '***'
    assert data['password'] == 'secret'
