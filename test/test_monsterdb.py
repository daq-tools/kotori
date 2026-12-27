# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import json

import pytest
from munch import Munch
from requests.exceptions import ConnectionError as RequestsConnectionError

from kotori.daq.storage.monsterdb import MonsterDBAdapter, MonsterDBError


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        if self._payload is None:
            raise ValueError("No JSON payload")
        return self._payload


def test_monsterdb_adapter_configuration():
    """
    Verify settings are normalized and HTTP session parameters are configured.
    """
    adapter = MonsterDBAdapter(settings={
        'host': 'monsterdb',
        'port': '8086',
        'admin_port': '8089',
        'timeout': '3.5',
        'pool_size': '25',
        'auto_create_database': 'false',
    }, database='lab')
    try:
        assert adapter.host_uri == 'http://monsterdb:8086'
        assert adapter.admin_uri == 'http://monsterdb:8089'
        assert adapter.database == 'lab'
        assert adapter.timeout == 3.5
        assert adapter.pool_size == 25
        assert adapter.auto_create_database is False
        assert adapter.auth is None
        assert 'Authorization' not in adapter.headers
    finally:
        adapter.close()


def test_monsterdb_adapter_auth_modes():
    """
    Verify token and basic authentication headers are configured properly.
    """
    token_adapter = MonsterDBAdapter(settings={
        'host': 'monsterdb',
        'token': 'secret-token',
        'username': 'ignored',
        'password': 'ignored',
    })
    try:
        assert token_adapter.headers['Authorization'] == 'Bearer secret-token'
        assert token_adapter.auth is None
    finally:
        token_adapter.close()

    basic_adapter = MonsterDBAdapter(settings={
        'host': 'monsterdb',
        'username': 'reader',
        'password': 'secret',
    })
    try:
        assert basic_adapter.auth == ('reader', 'secret')
        assert 'Authorization' not in basic_adapter.headers
    finally:
        basic_adapter.close()


def test_monsterdb_write_chunk():
    """
    Verify writes use the Influx Line Protocol endpoint with database and precision.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'}, database='lab')
    captured = {}

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, kwargs=kwargs)
        return FakeResponse(status_code=204)

    adapter.request = fake_request
    chunk = {
        'measurement': 'area42_node1_sensors',
        'tags': {'gateway': 'area42', 'node': 'node1'},
        'time_precision': 's',
        'time': 1583810982,
        'fields': {'temperature': 25.26},
    }
    meta = Munch(database='lab', measurement='area42_node1_sensors')
    try:
        assert adapter.write_chunk(meta, chunk) is True
    finally:
        adapter.close()

    assert captured['method'] == 'POST'
    assert captured['url'] == 'http://monsterdb:8086/write'
    assert captured['kwargs']['params'] == {'db': 'lab', 'precision': 's'}
    assert captured['kwargs']['headers']['Content-Type'] == 'text/plain; charset=utf-8'
    payload = captured['kwargs']['data'].decode('utf-8')
    assert payload.startswith('area42_node1_sensors,gateway=area42,node=node1 ')
    assert 'temperature=25.26' in payload
    assert payload.strip().endswith('1583810982')


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_monsterdb_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    adapter = MonsterDBAdapter.__new__(MonsterDBAdapter)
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


def test_monsterdb_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    adapter = MonsterDBAdapter.__new__(MonsterDBAdapter)
    attempted = []

    def write_single(meta, data):
        attempted.append(data)
        raise RequestsConnectionError('Connection failed')

    adapter.write_single = write_single

    with pytest.raises(RequestsConnectionError):
        adapter.write(None, [{'temperature': 21.42}, {'temperature': 42.84}])

    assert attempted == [{'temperature': 21.42}]


def test_monsterdb_write_single_creates_database():
    """
    Verify an unknown database is created before retrying the write.
    """
    adapter = MonsterDBAdapter.__new__(MonsterDBAdapter)
    adapter.auto_create_database = True
    adapter.host_uri = 'http://monsterdb:8086'
    calls = []

    def write_chunk(meta, chunk):
        if not calls:
            calls.append('write')
            raise MonsterDBError('unknown database lab', status_code=400, code='3D000')
        calls.append('retry')
        return True

    def create_database(database):
        calls.append(('create', database))

    adapter.write_chunk = write_chunk
    adapter.create_database = create_database
    meta = Munch(database='lab', measurement='sensors')
    assert adapter.write_single(meta, {'temperature': 42.84}) is True
    assert calls == ['write', ('create', 'lab'), 'retry']


def test_monsterdb_write_single_does_not_create_database_when_disabled():
    """
    Verify automatic database creation can be disabled.
    """
    adapter = MonsterDBAdapter.__new__(MonsterDBAdapter)
    adapter.auto_create_database = False
    adapter.host_uri = 'http://monsterdb:8086'

    def write_chunk(meta, chunk):
        raise MonsterDBError('unknown database lab', status_code=400, code='3D000')

    def create_database(database):
        raise AssertionError('create_database must not be called')

    adapter.write_chunk = write_chunk
    adapter.create_database = create_database
    meta = Munch(database='lab', measurement='sensors')
    with pytest.raises(MonsterDBError, match='unknown database'):
        adapter.write_single(meta, {'temperature': 42.84})


def test_monsterdb_create_database_graphql():
    """
    Verify database creation uses MonsterDB's GraphQL management API.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'})
    captured = {}

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, kwargs=kwargs)
        return FakeResponse(payload={
            'data': {
                'createDatabase': {
                    'state': 'APPLIED',
                    'requestId': 'req-1',
                    'issues': [],
                }
            }
        })

    adapter.request = fake_request
    try:
        adapter.create_database('lab')
    finally:
        adapter.close()

    assert captured['method'] == 'POST'
    assert captured['url'] == 'http://monsterdb:8089/graphql'
    assert 'createDatabase' in captured['kwargs']['json']['query']
    assert captured['kwargs']['json']['variables']['input']['name'] == 'lab'
    assert captured['kwargs']['json']['variables']['input']['requestId'].startswith('kotori-create-database-')


def test_monsterdb_create_database_ignores_existing_database():
    """
    Verify an already-existing database is treated as success.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'})
    adapter.request = lambda *args, **kwargs: FakeResponse(payload={
        'data': {
            'createDatabase': {
                'state': 'REJECTED',
                'issues': [{'code': '42P04', 'message': 'database already exists'}],
            }
        }
    })
    try:
        adapter.create_database('lab')
    finally:
        adapter.close()


def test_monsterdb_create_database_rejects_graphql_error():
    """
    Verify GraphQL errors are surfaced as MonsterDBError.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'})
    adapter.request = lambda *args, **kwargs: FakeResponse(payload={
        'errors': [{'message': 'permission denied'}]
    })
    try:
        with pytest.raises(MonsterDBError, match='permission denied'):
            adapter.create_database('lab')
    finally:
        adapter.close()


def test_monsterdb_query_resultset():
    """
    Verify InfluxQL query responses are converted into ResultSet records.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'}, database='lab')
    captured = {}

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, kwargs=kwargs)
        return FakeResponse(payload={
            'results': [{
                'statement_id': 0,
                'series': [{
                    'name': 'readings',
                    'columns': ['time', 'temperature'],
                    'values': [['2020-03-10T03:29:42Z', 25.26]],
                }],
            }]
        })

    adapter.request = fake_request
    try:
        result = adapter.query('SELECT * FROM readings', tdata=Munch(database='lab'))
        records = list(result.get_points())
    finally:
        adapter.close()

    assert captured['method'] == 'GET'
    assert captured['url'] == 'http://monsterdb:8086/query'
    assert captured['kwargs']['params'] == {
        'q': 'SELECT * FROM readings',
        'db': 'lab',
    }
    assert records == [{'time': '2020-03-10T03:29:42Z', 'temperature': 25.26}]


def test_monsterdb_query_unknown_database_returns_empty():
    """
    Verify querying a missing database returns an empty result.
    """
    adapter = MonsterDBAdapter(settings={'host': 'monsterdb'}, database='missing')
    adapter.request = lambda *args, **kwargs: (_ for _ in ()).throw(
        MonsterDBError('unknown database missing', status_code=400, code='3D000')
    )
    try:
        assert adapter.query('SELECT * FROM readings', tdata=Munch(database='missing')) == []
    finally:
        adapter.close()


def test_monsterdb_query_transformer():
    """
    Verify the MonsterDB query transformer produces InfluxQL expressions.
    """
    from kotori.io.protocol.monsterdb import QueryTransformer

    result = QueryTransformer.transform(Munch(
        database='lab',
        measurement='readings',
        **{'from': '2020-03-10T00:00:00.000Z', 'to': '2020-03-10T23:59:59.000Z'}
    ))
    assert result['expression'].startswith('SELECT * FROM readings')
    assert "time >= '2020-03-10 00:00:00.000'" in result['expression']
    assert "time <= '2020-03-10 23:59:59.000'" in result['expression']


def test_grafana_monsterdb_datasource():
    """
    Verify Grafana uses the built-in InfluxDB datasource in InfluxQL mode.
    """
    from kotori.daq.graphing.grafana.manager import GrafanaManager
    from kotori.daq.model import TimeseriesDatabaseType

    created = {}

    class FakeGrafanaApi:
        def create_datasource(self, name, payload):
            created['name'] = name
            created['payload'] = payload

    manager = GrafanaManager.__new__(GrafanaManager)
    manager.config = Munch(monsterdb=Munch(
        host='monsterdb',
        port='8086',
        username='',
        password='',
        token='',
    ))
    manager.dbtype = TimeseriesDatabaseType.MONSTERDB
    manager.grafana_api = FakeGrafanaApi()

    assert manager.create_datasource(Munch(database='lab')) == 'lab'
    assert created['payload'] == {
        'type': 'influxdb',
        'url': 'http://monsterdb:8086/',
        'database': 'lab',
    }


def test_grafana_monsterdb_datasource_auth():
    """
    Verify Grafana datasource provisioning supports basic auth and tokens.
    """
    from kotori.daq.graphing.grafana.manager import GrafanaManager
    from kotori.daq.model import TimeseriesDatabaseType

    created = []

    class FakeGrafanaApi:
        def create_datasource(self, name, payload):
            created.append(payload)

    manager = GrafanaManager.__new__(GrafanaManager)
    manager.grafana_api = FakeGrafanaApi()
    manager.dbtype = TimeseriesDatabaseType.MONSTERDB

    manager.config = Munch(monsterdb=Munch(
        host='monsterdb',
        port='8086',
        username='reader',
        password='secret',
    ))
    manager.create_datasource(Munch(database='lab'))
    assert created[-1]['user'] == 'reader'
    assert created[-1]['password'] == 'secret'

    manager.config = Munch(monsterdb=Munch(
        host='monsterdb',
        port='8086',
        token='token-secret',
    ))
    manager.create_datasource(Munch(database='lab'))
    assert created[-1]['jsonData']['httpHeaderName1'] == 'Authorization'
    assert created[-1]['secureJsonData']['httpHeaderValue1'] == 'Bearer token-secret'


def test_grafana_monsterdb_target():
    """
    Verify Grafana dashboard targets use the InfluxQL template for MonsterDB.
    """
    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.MONSTERDB,
        database_name='lab',
        measurement_sensors='readings',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    target = dashboard.get_target(panel=Munch(), measurement='readings', fieldname='temperature')
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['measurement'] == 'readings'
    assert 'SELECT mean("temperature") FROM "readings"' in rendered['query']


def test_get_database_type_monsterdb():
    """
    Verify MonsterDB backend selection from settings and target schemes.
    """
    from kotori.daq.model import TimeseriesDatabaseType, get_database_type

    assert get_database_type({'monsterdb': {}}) is TimeseriesDatabaseType.MONSTERDB
    assert get_database_type({'monsterdb': {}}, scheme='monsterdb') is TimeseriesDatabaseType.MONSTERDB
    assert get_database_type({'influxdb': {}}, scheme='monsterdb') is None
    assert get_database_type({'influxdb': {}, 'monsterdb': {}}) is TimeseriesDatabaseType.INFLUXDB1


def test_dataframe_query_uses_monsterdb_scheme(monkeypatch):
    """
    Verify export queries select the MonsterDB adapter for the monsterdb scheme.
    """
    import kotori.daq.storage.monsterdb
    from kotori.io.export.database import DataFrameQuery

    created = []

    class FakeAdapter:
        def __init__(self, **kwargs):
            created.append(kwargs)

        def query(self, *args, **kwargs):
            return []

    monkeypatch.setattr(kotori.daq.storage.monsterdb, 'MonsterDBAdapter', FakeAdapter)
    settings = {'monsterdb': {'host': 'monsterdb'}}
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='lab', expression='SELECT * FROM readings'),
    )

    DataFrameQuery(settings=settings, bucket=bucket, scheme='monsterdb').query()
    assert created == [{'settings': {'host': 'monsterdb'}, 'database': 'lab'}]
