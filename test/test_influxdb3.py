# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import pytest
import requests
from munch import Munch
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.influx3 import InfluxDB3Adapter


class FakeResponse:
    def __init__(self, status_code=200, text='', json_data=None):
        self.status_code = status_code
        self.text = text
        self._json_data = json_data

    def json(self):
        return self._json_data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}: {self.text}")


class FakeSession:
    def __init__(self, responses=None):
        self.responses = list(responses or [])
        self.headers = {}
        self.calls = []

    def _next(self):
        if len(self.responses) == 1:
            return self.responses[0]
        return self.responses.pop(0)

    def post(self, url, **kwargs):
        self.calls.append(('post', url, kwargs))
        return self._next()

    def get(self, url, **kwargs):
        self.calls.append(('get', url, kwargs))
        return self._next()


def test_influxdb3_adapter_configures_http_session():
    """
    Verify InfluxDB 3.x connection construction sets URL, timeout, and auth header.
    """
    adapter = InfluxDB3Adapter(settings={
        'url': 'http://localhost:8181/',
        'token': 'secret',
        'timeout': '15',
    })
    assert adapter.url == 'http://localhost:8181'
    assert adapter.token == 'secret'
    assert adapter.timeout == 15
    assert adapter.session.headers['Authorization'] == 'Bearer secret'

    anonymous = InfluxDB3Adapter(settings={'host': 'influx', 'port': '8181'})
    assert anonymous.url == 'http://influx:8181'
    assert 'Authorization' not in anonymous.session.headers


def test_influxdb3_write_accepts_dict_and_rejects_other_types():
    """
    Verify writes accept dictionaries and reject unsupported payload types.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    calls = []
    adapter.write_single = lambda meta, data: calls.append(data) or True

    assert adapter.write(Munch(database='database'), {'temperature': 42.84}) is True
    assert calls == [{'temperature': 42.84}]
    with pytest.raises(TypeError, match='not accepted'):
        adapter.write(Munch(database='database'), 'invalid')


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_influxdb3_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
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


def test_influxdb3_bulk_write_success_and_multiple_errors():
    """
    Verify successful bulk writes and reporting of the first of multiple errors.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.write_single = lambda meta, data: True
    assert adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}]) is True

    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        if data is None:
            raise ValueError('Invalid reading')
        return True

    adapter.write_single = write_single
    with pytest.raises(ValueError, match='Invalid reading'):
        adapter.write(None, [None, {'temperature': 42.84}, None])
    assert attempted == [None, {'temperature': 42.84}, None]


def test_influxdb3_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        raise RequestsConnectionError('Connection failed')

    adapter.write_single = write_single
    with pytest.raises(RequestsConnectionError):
        adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}])
    assert attempted == [{'temperature': 21.42}]


def test_influxdb3_write_single_format_error_is_raised():
    """
    Verify malformed readings report and re-raise formatting errors.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    meta = Munch(database='database', measurement='sensors')
    with pytest.raises(AssertionError, match='not a dictionary'):
        adapter.write_single(meta, 'invalid')


def test_influxdb3_write_single_propagates_connection_error():
    """
    Verify connection errors are logged and propagated by write_single.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.host_uri = 'http://localhost:8181'
    meta = Munch(database='database', measurement='sensors')

    def write_chunk(meta, chunk):
        raise RequestsConnectionError('Connection failed')

    adapter.write_chunk = write_chunk
    with pytest.raises(RequestsConnectionError, match='Connection failed'):
        adapter.write_single(meta, {'temperature': 42.84})


def test_influxdb3_write_single_propagates_other_errors():
    """
    Verify non-database errors are propagated without retrying.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    meta = Munch(database='database', measurement='sensors')

    def write_chunk(meta, chunk):
        raise RuntimeError('Storage failed')

    adapter.write_chunk = write_chunk
    with pytest.raises(RuntimeError, match='Storage failed'):
        adapter.write_single(meta, {'temperature': 42.84})


def test_influxdb3_write_creates_database_on_not_found():
    """
    Verify writes create a missing database and retry the write.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    calls = []

    def write_chunk(meta, chunk):
        if not calls:
            calls.append('write')
            response = FakeResponse(status_code=404, text='database not found')
            raise requests.HTTPError('HTTP 404', response=response)
        calls.append('retry')
        return True

    adapter.write_chunk = write_chunk
    adapter.create_database = lambda database: calls.append(('create', database))
    meta = Munch(database='kotori_test', measurement='sensors')
    assert adapter.write_single(meta, {'temperature': 42.84}) is True
    assert calls == ['write', ('create', 'kotori_test'), 'retry']


def test_influxdb3_is_database_not_found_error():
    """
    Verify database-not-found detection handles status and response text.
    """
    assert InfluxDB3Adapter.is_database_not_found_error(Exception('other')) is False
    assert InfluxDB3Adapter.is_database_not_found_error(
        requests.HTTPError(response=FakeResponse(status_code=404))) is True
    assert InfluxDB3Adapter.is_database_not_found_error(
        requests.HTTPError(response=FakeResponse(status_code=400, text='Database not found'))) is True
    assert InfluxDB3Adapter.is_database_not_found_error(
        requests.HTTPError(response=FakeResponse(status_code=400, text='table not found'))) is False


def test_influxdb3_create_database():
    """
    Verify database creation handles success, conflicts, and errors.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.url = 'http://localhost:8181'
    adapter.timeout = 10
    adapter.session = FakeSession([
        FakeResponse(status_code=200),
        FakeResponse(status_code=409, text='exists'),
        FakeResponse(status_code=500, text='error'),
    ])
    adapter.create_database('database')
    assert adapter.session.calls[0][2]['json'] == {'db': 'database'}
    adapter.create_database('database')
    with pytest.raises(requests.HTTPError):
        adapter.create_database('database')


@pytest.mark.parametrize('timestamp, precision, microsecond', [
    (1583810982, 's', 0),
    (1583810982123, 'ms', 123000),
    (1583810982123456, 'u', 123456),
    (1583810982123456789, 'n', 123456),
])
def test_influxdb3_normalize_epoch_timestamp(timestamp, precision, microsecond):
    """
    Verify numeric epoch timestamps are converted to UTC with the correct precision.
    """
    assert InfluxDB3Adapter.normalize_timestamp(timestamp, precision) == \
        datetime(2020, 3, 10, 3, 29, 42, microsecond, tzinfo=timezone.utc)


def test_influxdb3_normalize_timestamp_defaults_and_unknown_precision():
    """
    Verify default millisecond normalization and rejection of unknown precisions.
    """
    assert InfluxDB3Adapter.normalize_timestamp(1583810982123, None) == \
        datetime(2020, 3, 10, 3, 29, 42, 123000, tzinfo=timezone.utc)
    timestamp = datetime(2020, 3, 10, 2, 38, 37, 937059, tzinfo=timezone.utc)
    assert InfluxDB3Adapter.normalize_timestamp(timestamp, 'n') is timestamp
    with pytest.raises(ValueError, match='Unknown timestamp precision'):
        InfluxDB3Adapter.normalize_timestamp(1583810982, 'fs')


def test_influxdb3_format_point():
    """
    Verify formatted chunks convert to line protocol with tags, fields, and time.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    point = adapter.format_point({
        'measurement': 'sensors',
        'tags': {'location': 'balcony'},
        'fields': {'temperature': 42.84},
        'time': 1583810982,
        'time_precision': 's',
    })
    assert point.to_line_protocol() == 'sensors,location=balcony temperature=42.84 1583810982000000000'

    point = adapter.format_point({
        'measurement': 'sensors',
        'fields': {'temperature': 42.84},
        'time': 1583810982123456789,
        'time_precision': 'n',
    })
    assert point.to_line_protocol().endswith(' 1583810982123456789')

    point = adapter.format_point({
        'measurement': 'sensors',
        'fields': {'temperature': 42.84},
        'time': 1583810982.5,
        'time_precision': 's',
    })
    assert point.to_line_protocol().endswith(' 1583810982500000000')

    point = adapter.format_point({
        'measurement': 'sensors',
        'fields': {'temperature': 42.84},
    })
    assert point.to_line_protocol().startswith('sensors temperature=42.84')


def test_influxdb3_write_chunk():
    """
    Verify write_chunk posts line protocol and reports success or HTTP errors.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.url = 'http://localhost:8181'
    adapter.timeout = 10
    adapter.database = 'default-database'
    adapter.databases_written_once = set()
    adapter.session = FakeSession([
        FakeResponse(status_code=204),
        FakeResponse(status_code=400, text='bad line'),
    ])

    chunk = {'measurement': 'sensors', 'tags': {}, 'fields': {'temperature': 42.84}}
    assert adapter.write_chunk(Munch(database='database'), chunk) is True
    method, url, kwargs = adapter.session.calls[0]
    assert method == 'post'
    assert url == 'http://localhost:8181/api/v3/write_lp'
    assert kwargs['params'] == {'db': 'database', 'precision': 'ns'}
    assert kwargs['data'].startswith(b'sensors temperature=42.84')
    assert adapter.databases_written_once == {'database'}

    with pytest.raises(requests.HTTPError):
        adapter.write_chunk(Munch(database='database'), chunk)

    adapter.session.responses = [FakeResponse(status_code=204)]
    assert adapter.write_chunk(Munch(database=None), chunk) is True
    assert adapter.session.calls[-1][2]['params']['db'] == 'default-database'


def test_influxdb3_query():
    """
    Verify query sends SQL to the query API and converts JSON rows.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.url = 'http://localhost:8181'
    adapter.timeout = 10
    adapter.database = 'default-database'
    adapter.session = FakeSession([
        FakeResponse(status_code=200, json_data=[
            {'temperature': 25.26, 'time': '2020-03-10T03:29:42'},
        ]),
    ])

    records = adapter.query('SELECT * FROM "sensors"', tdata=Munch(database='database'))
    method, url, kwargs = adapter.session.calls[0]
    assert method == 'get'
    assert url == 'http://localhost:8181/api/v3/query_sql'
    assert kwargs['params'] == {
        'db': 'database',
        'q': 'SELECT * FROM "sensors"',
        'format': 'json',
    }
    assert records == [{'time': '2020-03-10T03:29:42Z', 'temperature': 25.26}]

    adapter.session.responses = [FakeResponse(status_code=200, json_data=[])]
    assert adapter.query('SELECT * FROM "sensors"', tdata=None) == []
    assert adapter.session.calls[-1][2]['params']['db'] == 'default-database'


def test_influxdb3_query_missing_resources_and_errors():
    """
    Verify missing tables/databases return empty results and other errors propagate.
    """
    adapter = InfluxDB3Adapter.__new__(InfluxDB3Adapter)
    adapter.url = 'http://localhost:8181'
    adapter.timeout = 10
    adapter.session = FakeSession([
        FakeResponse(status_code=404, text='database not found'),
        FakeResponse(status_code=400, text="table 'missing' not found"),
        FakeResponse(status_code=500, text='internal error'),
    ])
    assert adapter.query('query') == []
    assert adapter.query('query') == []
    with pytest.raises(requests.HTTPError):
        adapter.query('query')


def test_influxdb3_normalize_query_time():
    """
    Verify query timestamps are normalized to UTC strings.
    """
    assert InfluxDB3Adapter.normalize_query_time(None) is None
    assert InfluxDB3Adapter.normalize_query_time(datetime(2020, 3, 10, 3, 29, 42)) == \
        '2020-03-10T03:29:42Z'
    assert InfluxDB3Adapter.normalize_query_time(
        datetime(2020, 3, 10, 4, 29, 42, tzinfo=timezone.utc)) == '2020-03-10T04:29:42Z'
    assert InfluxDB3Adapter.normalize_query_time('2020-03-10T03:29:42Z') == '2020-03-10T03:29:42Z'
    assert InfluxDB3Adapter.normalize_query_time('2020-03-10T04:29:42+01:00') == \
        '2020-03-10T04:29:42+01:00'
    assert InfluxDB3Adapter.normalize_query_time('2020-03-10T03:29:42') == '2020-03-10T03:29:42Z'
    assert InfluxDB3Adapter.normalize_query_time(1583810982) == 1583810982


def test_influxdb3_convert_query_result():
    """
    Verify query rows convert to ordered records with time first.
    """
    assert InfluxDB3Adapter.convert_query_result(None) == []
    rows = [
        {'temperature': 25.26, 'time': '2020-03-10T03:29:42'},
        {'humidity': 51.8},
    ]
    records = InfluxDB3Adapter.convert_query_result(rows)
    assert list(records[0].keys()) == ['time', 'temperature']
    assert records[0]['time'] == '2020-03-10T03:29:42Z'
    assert records[1] == {'humidity': 51.8}


def test_influxdb3_get_tags():
    """
    Verify tags are projected from topology metadata.
    """
    assert InfluxDB3Adapter.get_tags({'gateway': 'area42', 'node': 'node1', 'temperature': 42.84}) == \
        {'gateway': 'area42', 'node': 'node1'}


def test_flux_sql_query_transformer():
    """
    Verify InfluxDB 3.x SQL export queries include quoted table and date range.
    """
    from kotori.io.protocol.influx3 import QueryTransformer

    data = Munch(
        database='kotori-test',
        measurement='sensor_readings',
        **{'from': '2020-03-10T00:00:00.000Z', 'to': '2020-03-10T23:59:59.000Z'},
    )
    result = QueryTransformer.transform(data)
    expression = result['expression']
    assert expression == (
        'SELECT * FROM "sensor_readings" '
        "WHERE time >= '2020-03-10 00:00:00.000' "
        "AND time <= '2020-03-10 23:59:59.000';"
    )
    with pytest.raises(ValueError):
        QueryTransformer.transform(Munch(database='x', measurement='foo;bar'))


def test_sql_query_helpers():
    """
    Verify SQL quote helpers and dashboard/annotation query builders.
    """
    from kotori.io.protocol.influx3 import (
        build_sql_annotation_query,
        build_sql_dashboard_query,
        quote_influx_identifier,
        quote_influx_literal,
    )

    assert quote_influx_identifier('a"b') == '"a""b"'
    assert quote_influx_literal("a'b") == "'a''b'"
    query = build_sql_dashboard_query(
        measurement='sensor readings',
        fieldname='temp"1',
        tags={'location': "bal'cony"},
    )
    assert 'FROM "sensor readings"' in query
    assert 'MEAN("temp""1") AS "temp""1"' in query
    assert '"location" = \'bal\'\'cony\'' in query
    assert 'GROUP BY $__dateBin(time) ORDER BY time' in query
    assert build_sql_annotation_query('events') == \
        'SELECT time, title, text, tags FROM "events" WHERE $__timeFilter(time)'


def test_get_database_type_influxdb3():
    """
    Verify database type selection supports InfluxDB 3.x sections and versions.
    """
    from kotori.daq.model import TimeseriesDatabaseType, get_database_type, get_influxdb_settings

    assert get_database_type({'influxdb3': {}}) is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb': {'version': '3'}}) is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb': {'version': '3.12.4'}}) is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb': {'version': '1.8'}}) is TimeseriesDatabaseType.INFLUXDB1
    assert get_database_type({'influxdb3': {}, 'cratedb': {}}) is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb3': {}}, scheme='influxdb3') is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb': {'version': '3'}}, scheme='influxdb3') is TimeseriesDatabaseType.INFLUXDB3
    assert get_database_type({'influxdb': {}}, scheme='influxdb3') is None
    assert get_database_type({'influxdb3': {}}, scheme='influxdb2') is None
    assert get_database_type({'influxdb': {'version': '3'}}, scheme='influxdb') is TimeseriesDatabaseType.INFLUXDB3
    assert get_influxdb_settings({'influxdb3': {'url': 'http://influx3'}},
                                 TimeseriesDatabaseType.INFLUXDB3) == {'url': 'http://influx3'}
    assert get_influxdb_settings({'influxdb': {'version': '3', 'url': 'http://influx3'}},
                                 TimeseriesDatabaseType.INFLUXDB3) == {'version': '3', 'url': 'http://influx3'}


def test_dataframe_query_uses_influxdb3_adapter(monkeypatch):
    """
    Verify export queries select the InfluxDB 3.x adapter for its target scheme.
    """
    import kotori.daq.storage.influx3
    from kotori.io.export.database import DataFrameQuery

    created = []

    class FakeAdapter:
        def __init__(self, **kwargs):
            created.append(kwargs)

        def query(self, *args, **kwargs):
            return []

    monkeypatch.setattr(kotori.daq.storage.influx3, 'InfluxDB3Adapter', FakeAdapter)
    settings = {'influxdb3': {'url': 'http://influx3', 'token': 'secret'}}
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='database', expression='SELECT * FROM "sensors"'),
    )

    DataFrameQuery(settings=settings, bucket=bucket, scheme='influxdb3').query()
    assert created == [{
        'settings': {'url': 'http://influx3', 'token': 'secret'},
        'database': 'database',
    }]


def test_grafana_influxdb3_datasource_uses_sql_and_token():
    """
    Verify Grafana InfluxDB 3.x datasources use SQL and keep tokens secure.
    """
    from kotori.daq.graphing.grafana.manager import GrafanaManager
    from kotori.daq.model import TimeseriesDatabaseType

    created = {}

    class FakeGrafanaApi:
        def create_datasource(self, name, payload):
            created['name'] = name
            created['payload'] = payload

    manager = GrafanaManager.__new__(GrafanaManager)
    manager.config = Munch(influxdb3=Munch(
        url='http://influxdb3:8181',
        token='secret-token',
    ))
    manager.dbtype = TimeseriesDatabaseType.INFLUXDB3
    manager.grafana_api = FakeGrafanaApi()

    assert manager.create_datasource(Munch(database='database')) == 'database'
    payload = created['payload']
    assert payload['type'] == 'influxdb'
    assert payload['url'] == 'http://influxdb3:8181/'
    assert payload['jsonData']['version'] == 'SQL'
    assert payload['jsonData']['dbName'] == 'database'
    assert payload['jsonData']['httpMode'] == 'POST'
    assert payload['jsonData']['insecureGrpc'] is True
    assert payload['secureJsonData']['token'] == 'secret-token'
    assert 'token' not in payload and 'password' not in payload

    manager.config['influxdb3'] = Munch(host='influxdb3', port='8181', token='x', insecure_grpc='false')
    manager.create_datasource(Munch(database='database'))
    assert created['payload']['jsonData']['insecureGrpc'] is False


def test_grafana_influxdb3_target_uses_sql_query():
    """
    Verify InfluxDB 3.x Grafana targets encode SQL queries safely.
    """
    import json

    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB3,
        database_name='database',
        measurement_sensors='sensor readings',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    fieldname = 'sensor"A\\B'
    target = dashboard.get_target(panel=Munch(), measurement='sensor readings', fieldname=fieldname)
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['alias'] == fieldname
    assert rendered['measurement'] == 'sensor readings'
    assert 'FROM "sensor readings"' in rendered['query']
    assert 'MEAN("sensor""A\\B")' in rendered['query']

    annotation = dashboard.build_annotation('ds', 'events')
    assert annotation['query'] == 'SELECT time, title, text, tags FROM "events" WHERE $__timeFilter(time)'
