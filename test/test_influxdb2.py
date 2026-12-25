# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import pytest
from influxdb_client.rest import ApiException
from munch import Munch
from requests.exceptions import ConnectionError as RequestsConnectionError


def test_influxdb2_adapter_configures_client(monkeypatch):
    """
    Verify InfluxDB 2.x connection construction uses URL, token, org, and timeout.
    """
    captured = {}

    def fake_client(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr('kotori.daq.storage.influx2.InfluxDBClient', fake_client)
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    InfluxDB2Adapter(settings={
        'url': 'http://localhost:8086',
        'token': 'secret',
        'org': 'kotori',
        'timeout': '15000',
    })
    assert captured == {
        'url': 'http://localhost:8086',
        'token': 'secret',
        'org': 'kotori',
        'timeout': 15000,
    }


def test_influxdb2_adapter_derives_url_from_host_port(monkeypatch):
    """
    Verify classic host/port settings produce an InfluxDB 2.x URL.
    """
    captured = {}

    def fake_client(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr('kotori.daq.storage.influx2.InfluxDBClient', fake_client)
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter(settings={'host': 'influx', 'port': '8086'})
    assert adapter.url == 'http://influx:8086'
    assert captured['url'] == 'http://influx:8086'


@pytest.mark.parametrize('error', [
    AssertionError('Data payload is not a dictionary'),
    TypeError('Invalid data'),
    ValueError('Invalid timestamp'),
    OverflowError('int too large to convert to float'),
])
def test_influxdb2_bulk_write_attempts_all_readings(error):
    """
    Verify malformed bulk readings do not prevent subsequent readings from being written.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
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


def test_influxdb2_bulk_write_stops_on_connection_error():
    """
    Verify connection errors stop bulk writes instead of retrying every reading.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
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
def test_influxdb2_normalize_epoch_timestamp(timestamp, precision, microsecond):
    """
    Verify numeric epoch timestamps are converted to UTC with the correct precision.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    assert InfluxDB2Adapter.normalize_timestamp(timestamp, precision) == \
        datetime(2020, 3, 10, 3, 29, 42, microsecond, tzinfo=timezone.utc)


def test_influxdb2_normalize_timestamp_preserves_datetime():
    """
    Verify parsed datetime timestamps pass through unchanged.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    timestamp = datetime(2020, 3, 10, 2, 38, 37, 937059, tzinfo=timezone.utc)
    assert InfluxDB2Adapter.normalize_timestamp(timestamp, 'n') is timestamp


def test_influxdb2_format_point():
    """
    Verify formatted chunks convert to InfluxDB line protocol with tags and fields.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    point = adapter.format_point({
        'measurement': 'sensors',
        'tags': {'location': 'balcony'},
        'fields': {'temperature': 42.84},
        'time': 1583810982,
        'time_precision': 's',
    })
    line = point.to_line_protocol()
    assert line.startswith('sensors,location=balcony temperature=42.84 1583810982000000000')


def test_influxdb2_write_creates_bucket_on_not_found():
    """
    Verify writes create a missing bucket and retry the write.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    calls = []

    def write_chunk(meta, chunk):
        if not calls:
            calls.append('write')
            raise ApiException(status=404, reason='bucket not found')
        calls.append('retry')
        return True

    def create_bucket(bucket_name):
        calls.append(('create', bucket_name))

    adapter.write_chunk = write_chunk
    adapter.create_bucket = create_bucket
    meta = Munch(database='kotori_test', measurement='sensors')
    assert adapter.write_single(meta, {'temperature': 42.84}) is True
    assert calls == ['write', ('create', 'kotori_test'), 'retry']


def test_influxdb2_convert_query_result():
    """
    Verify pivoted Flux tables convert into classic time series records.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    class FakeRecord:
        values = {
            '_time': datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc),
            '_measurement': 'sensors',
            'location': 'balcony',
            'humidity': 51.8,
            'temperature': 25.26,
        }

    class FakeTable:
        records = [FakeRecord(), FakeRecord()]

    records = InfluxDB2Adapter.convert_query_result([FakeTable()])
    assert len(records) == 2
    assert list(records[0].keys()) == ['time', 'location', 'humidity', 'temperature']
    assert records[0]['time'] == datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc)
    assert records[0]['temperature'] == 25.26


def test_flux_query_transformer():
    """
    Verify Flux export queries include bucket, measurement, and date range.
    """
    from kotori.io.protocol.influx2 import QueryTransformer

    data = Munch(
        database='kotori-test',
        measurement='sensor readings',
        **{'from': '2020-03-10T00:00:00.000Z', 'to': '2020-03-10T23:59:59.000Z'},
    )
    result = QueryTransformer.transform(data)
    expression = result['expression']
    assert 'from(bucket: "kotori-test")' in expression
    assert 'range(start: 2020-03-10T00:00:00Z, stop: 2020-03-10T23:59:59Z)' in expression
    assert 'r._measurement == "sensor readings"' in expression
    assert 'pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")' in expression


def test_get_database_type_influxdb2():
    """
    Verify database type selection supports InfluxDB 2.x sections and versions.
    """
    from kotori.daq.model import TimeseriesDatabaseType, get_database_type, get_influxdb_settings

    assert get_database_type({'influxdb2': {}}) is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb': {'version': '2'}}) is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb': {'version': '2.7.1'}}) is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb': {'version': '1.8'}}) is TimeseriesDatabaseType.INFLUXDB1
    assert get_database_type({'influxdb2': {}, 'cratedb': {}}) is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb2': {}}, scheme='influxdb2') is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb': {'version': '2'}}, scheme='influxdb2') is TimeseriesDatabaseType.INFLUXDB2
    assert get_database_type({'influxdb': {}}, scheme='influxdb2') is None
    assert get_database_type({'influxdb2': {}}, scheme='influxdb') is None
    assert get_database_type({'influxdb': {'version': '2'}}, scheme='influxdb') is TimeseriesDatabaseType.INFLUXDB2
    assert get_influxdb_settings({'influxdb2': {'url': 'http://influx2'}},
                                 TimeseriesDatabaseType.INFLUXDB2) == {'url': 'http://influx2'}


def test_dataframe_query_uses_influxdb2_adapter(monkeypatch):
    """
    Verify export queries select the InfluxDB 2.x adapter for its target scheme.
    """
    import kotori.daq.storage.influx2
    from kotori.io.export.database import DataFrameQuery

    created = []

    class FakeAdapter:
        def __init__(self, **kwargs):
            created.append(kwargs)

        def query(self, *args, **kwargs):
            return []

    monkeypatch.setattr(kotori.daq.storage.influx2, 'InfluxDB2Adapter', FakeAdapter)
    settings = {'influxdb2': {'url': 'http://influx2', 'token': 'secret', 'org': 'kotori'}}
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='bucket', expression='from(bucket: "bucket")'),
    )

    DataFrameQuery(settings=settings, bucket=bucket, scheme='influxdb2').query()
    assert created == [{
        'settings': {'url': 'http://influx2', 'token': 'secret', 'org': 'kotori'},
        'database': 'bucket',
    }]


def test_grafana_influxdb2_datasource_uses_flux_and_token():
    """
    Verify Grafana InfluxDB 2.x datasources use Flux and keep tokens secure.
    """
    from kotori.daq.graphing.grafana.manager import GrafanaManager
    from kotori.daq.model import TimeseriesDatabaseType

    created = {}

    class FakeGrafanaApi:
        def create_datasource(self, name, payload):
            created['name'] = name
            created['payload'] = payload

    manager = GrafanaManager.__new__(GrafanaManager)
    manager.config = Munch(influxdb2=Munch(
        url='http://influxdb2:8086',
        token='secret-token',
        org='kotori',
    ))
    manager.dbtype = TimeseriesDatabaseType.INFLUXDB2
    manager.grafana_api = FakeGrafanaApi()

    assert manager.create_datasource(Munch(database='bucket')) == 'bucket'
    payload = created['payload']
    assert payload['type'] == 'influxdb'
    assert payload['url'] == 'http://influxdb2:8086/'
    assert payload['jsonData']['version'] == 'Flux'
    assert payload['jsonData']['organization'] == 'kotori'
    assert payload['jsonData']['defaultBucket'] == 'bucket'
    assert payload['secureJsonData']['token'] == 'secret-token'
    assert 'token' not in payload and 'password' not in payload


def test_grafana_influxdb2_target_uses_flux_query():
    """
    Verify InfluxDB 2.x Grafana targets encode Flux queries safely.
    """
    import json

    from kotori.daq.graphing.grafana.dashboard import GrafanaDashboard, GrafanaDashboardModel
    from kotori.daq.model import TimeseriesDatabaseType

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB2,
        database_name='my bucket',
        measurement_sensors='sensor readings',
        measurement_events='events',
    )
    dashboard = GrafanaDashboard(model=model)
    fieldname = 'sensor"A\\B'
    target = dashboard.get_target(panel=Munch(), measurement='sensor readings', fieldname=fieldname)
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['alias'] == fieldname
    assert rendered['measurement'] == 'sensor readings'
    assert 'from(bucket: "my bucket")' in rendered['query']
    assert 'r._measurement == "sensor readings"' in rendered['query']
    assert 'r._field == "sensor\\"A\\\\B"' in rendered['query']
    assert 'aggregateWindow' in rendered['query']
