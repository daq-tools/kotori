# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import date, datetime, timezone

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
    (1583810982123456, 'u', 123456),
    (1583810982123456789, 'n', 123456),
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

    point = adapter.format_point({
        'measurement': 'sensors',
        'fields': {'temperature': 42.84},
        'time': 1583810982123456789,
        'time_precision': 'n',
    })
    assert point.to_line_protocol().endswith(' 1583810982123456789')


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


def test_influxdb2_write_creates_fallback_bucket_on_not_found():
    """
    Verify bucket recovery uses the configured fallback bucket when metadata omits it.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.database = 'default-bucket'
    calls = []

    def write_chunk(meta, chunk):
        if not calls:
            calls.append('write')
            raise ApiException(status=404, reason='bucket not found')
        calls.append('retry')
        return True

    adapter.write_chunk = write_chunk
    adapter.create_bucket = lambda bucket_name: calls.append(('create', bucket_name))
    meta = Munch(database=None, measurement='sensors')
    assert adapter.write_single(meta, {'temperature': 42.84}) is True
    assert calls == ['write', ('create', 'default-bucket'), 'retry']


def test_influxdb2_write_preserves_nanosecond_timestamp(monkeypatch):
    """
    Verify integer nanosecond timestamps stay exact through the complete write path.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.databases_written_once = set()
    written = []

    class FakeWriteApi:
        def write(self, bucket, record):
            written.append(record.to_line_protocol())

    adapter._write_api = FakeWriteApi()
    meta = Munch(database='bucket', measurement='sensors')
    for timestamp in (1583810982123456789, 1583810982123456790):
        assert adapter.write(meta, {'timestamp': timestamp, 'temperature': 42.84}) is True

    assert written[0].endswith(' 1583810982123456789')
    assert written[1].endswith(' 1583810982123456790')


def test_influxdb2_convert_query_result():
    """
    Verify pivoted Flux tables convert into classic time series records.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    class FakeRecord:
        values = {
            '_time': datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc),
            '_measurement': 'sensors',
            '_hex_': '0901000040064801f2',
            'location': 'balcony',
            'humidity': 51.8,
            'temperature': 25.26,
        }

    class FakeTable:
        records = [FakeRecord(), FakeRecord()]

    records = InfluxDB2Adapter.convert_query_result([FakeTable()])
    assert len(records) == 2
    assert list(records[0].keys()) == ['time', '_hex_', 'location', 'humidity', 'temperature']
    assert records[0]['time'] == datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc)
    assert records[0]['_hex_'] == '0901000040064801f2'
    assert '_measurement' not in records[0]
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
    assert 'range(start: 2020-03-10T00:00:00Z, stop: 2020-03-10T23:59:59.000000001Z)' in expression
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


def test_dataframe_query_preserves_columns_from_all_records(monkeypatch):
    """
    Verify DataFrame exports include columns present only in later records.
    """
    import kotori.daq.storage.influx2
    from kotori.io.export.database import DataFrameQuery

    class FakeAdapter:
        def __init__(self, **kwargs):
            pass

        def query(self, *args, **kwargs):
            return [
                {'time': '2020-03-10T03:29:42Z', 'temperature': 1.0},
                {'temperature': 2.0, 'time': '2020-03-10T03:29:43Z', 'humidity': 3.0},
            ]

    monkeypatch.setattr(kotori.daq.storage.influx2, 'InfluxDB2Adapter', FakeAdapter)
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='bucket', expression='from(bucket: "bucket")'),
    )
    df = DataFrameQuery(
        settings={'influxdb2': {'url': 'http://influx2'}},
        bucket=bucket,
        scheme='influxdb2',
    ).query()
    assert list(df.columns) == ['time', 'temperature', 'humidity']
    assert df.loc[1, 'humidity'] == 3.0


def test_dataframe_query_handles_mixed_rfc3339_precision(monkeypatch):
    """
    Verify mixed whole-second and nanosecond RFC3339 timestamps convert correctly.
    """
    import kotori.daq.storage.influx2
    from kotori.io.export.database import DataFrameQuery

    class FakeAdapter:
        def __init__(self, **kwargs):
            pass

        def query(self, *args, **kwargs):
            return [
                {'time': '2020-03-10T03:29:42Z', 'temperature': 1.0},
                {'time': '2020-03-10T03:29:43.123456789Z', 'temperature': 2.0},
            ]

    monkeypatch.setattr(kotori.daq.storage.influx2, 'InfluxDB2Adapter', FakeAdapter)
    bucket = Munch(
        request=Munch(),
        tdata=Munch(database='bucket', expression='from(bucket: "bucket")'),
    )
    df = DataFrameQuery(
        settings={'influxdb2': {'url': 'http://influx2'}},
        bucket=bucket,
        scheme='influxdb2',
    ).query()
    assert int(df['time'].iloc[0].value) == 1583810982000000000
    assert int(df['time'].iloc[1].value) == 1583810983123456789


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

    manager.config = Munch(influxdb2=Munch(
        scheme='https',
        host='influxdb2',
        port='8086',
        token='secret-token',
        org='kotori',
    ))
    manager.create_datasource(Munch(database='bucket'))
    assert created['payload']['url'] == 'https://influxdb2:8086/'

    manager.config = Munch(influxdb2=Munch(
        url='http://influxdb2:8086',
        token='secret-token',
        org_id='org-id',
    ))
    manager.create_datasource(Munch(database='bucket'))
    assert created['payload']['jsonData']['organization'] == 'org-id'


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

    annotation = dashboard.build_annotation('ds', 'events')
    assert 'r._measurement == "events"' in annotation['query']
    assert 'aggregateWindow' not in annotation['query']
    assert 'r._field == "title"' not in annotation['query']
    assert 'pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")' in annotation['query']

    quoted_measurement = 'foo_bar"x\\y'
    target = dashboard.get_target(panel=Munch(), measurement=quoted_measurement, fieldname='temperature')
    rendered = json.loads(dashboard.build_target(target))
    assert rendered['measurement'] == quoted_measurement
    assert 'r._measurement == "foo_bar\\"x\\\\y"' in rendered['query']

    dashboard.dashboard_data = {'annotations': {'list': [{
        'name': 'Events events',
        'query': 'SELECT * FROM "events" WHERE $timeFilter',
        'datasource': 'ds',
    }]}}
    assert dashboard.update_annotations('events') is True
    annotation = dashboard.dashboard_data['annotations']['list'][0]
    assert 'from(bucket: "my bucket")' in annotation['query']
    assert dashboard.update_annotations('events') is False


def test_grafana_influxdb2_replaces_influxdb1_targets_on_backend_change():
    """
    Verify existing InfluxQL targets are regenerated as Flux targets for InfluxDB 2.x.
    """
    from kotori.daq.graphing.grafana.dashboard import (
        GrafanaDashboardBuilder,
        GrafanaDashboardModel,
    )
    from kotori.daq.model import TimeseriesDatabaseType

    created = []

    class FakeGrafanaApi:
        def ensure_instant_folder(self):
            return {'id': 1}

        def get_dashboard(self, name):
            return {
                'schemaVersion': 16,
                'panels': [{
                    'id': 1,
                    'title': 'sensors',
                    'targets': [{
                        'alias': 'temperature',
                        'measurement': 'sensors',
                        'query': 'SELECT mean("temperature") FROM "sensors" WHERE $timeFilter',
                        'rawQuery': False,
                    }],
                }],
                'annotations': {'list': []},
            }

        def create_dashboard(self, dashboard, name=None):
            created.append(dashboard.dashboard_data)

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB2,
        database_name='bucket',
        measurement_sensors='sensors',
        measurement_events='events',
    )
    builder = GrafanaDashboardBuilder(
        grafana_api=FakeGrafanaApi(),
        channel=Munch(realm='realm'),
        topology=Munch(),
        model=model,
    )
    builder.make(data={'temperature': 42.84})
    assert len(created) == 1
    targets = created[0]['panels'][0]['targets']
    assert len(targets) == 1
    assert targets[0]['rawQuery'] is True
    assert targets[0]['query'].startswith('from(bucket: "bucket")')
    assert builder.target_matches_backend({
        'rawQuery': True,
        'query': 'import "influxdata/influxdb/schema"\nfrom(bucket: "bucket")',
    }) is True


def test_grafana_influxdb1_preserves_structured_targets():
    """
    Verify structured InfluxQL targets without raw query text are preserved.
    """
    from kotori.daq.graphing.grafana.dashboard import (
        GrafanaDashboardBuilder,
        GrafanaDashboardModel,
    )
    from kotori.daq.model import TimeseriesDatabaseType

    created = []
    structured_target = {
        'measurement': 'sensors',
        'rawQuery': False,
        'select': [[{'type': 'field', 'params': ['temperature']}]],
        'tags': [],
    }

    class FakeGrafanaApi:
        def ensure_instant_folder(self):
            return {'id': 1}

        def get_dashboard(self, name):
            return {
                'schemaVersion': 16,
                'panels': [{
                    'id': 1,
                    'title': 'sensors',
                    'targets': [structured_target],
                }],
                'annotations': {'list': []},
            }

        def create_dashboard(self, dashboard, name=None):
            created.append(dashboard.dashboard_data)

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB1,
        database_name='sensors',
        measurement_sensors='sensors',
        measurement_events='events',
    )
    builder = GrafanaDashboardBuilder(
        grafana_api=FakeGrafanaApi(),
        channel=Munch(realm='realm'),
        topology=Munch(),
        model=model,
    )
    assert builder.target_matches_backend(structured_target) is True
    builder.make(data={'temperature': 42.84})
    targets = created[0]['panels'][0]['targets']
    assert structured_target in targets


@pytest.mark.parametrize('query', [
    'SELECT max("temperature") FROM "sensors" WHERE "node" = \'node-1\' AND $timeFilter GROUP BY time($interval)',
    'SELECT\nmax("temperature") FROM "sensors" WHERE "node" = \'node-1\' AND $timeFilter GROUP BY time($interval)',
    'SELECT\tmax("temperature") FROM "sensors" WHERE "node" = \'node-1\' AND $timeFilter GROUP BY time($interval)',
])
def test_grafana_influxdb1_preserves_raw_query_targets(query):
    """
    Verify raw InfluxQL targets remain unchanged on an InfluxDB 1.x backend.
    """
    from kotori.daq.graphing.grafana.dashboard import (
        GrafanaDashboardBuilder,
        GrafanaDashboardModel,
    )
    from kotori.daq.model import TimeseriesDatabaseType

    created = []
    raw_target = {
        'alias': 'temperature',
        'measurement': 'sensors',
        'query': query,
        'rawQuery': True,
    }
    expected_target = dict(raw_target)

    class FakeGrafanaApi:
        def ensure_instant_folder(self):
            return {'id': 1}

        def get_dashboard(self, name):
            return {
                'schemaVersion': 16,
                'panels': [{
                    'id': 1,
                    'title': 'sensors',
                    'targets': [raw_target],
                }],
                'annotations': {'list': []},
            }

        def create_dashboard(self, dashboard, name=None):
            created.append(dashboard.dashboard_data)

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB1,
        database_name='sensors',
        measurement_sensors='sensors',
        measurement_events='events',
    )
    builder = GrafanaDashboardBuilder(
        grafana_api=FakeGrafanaApi(),
        channel=Munch(realm='realm'),
        topology=Munch(),
        model=model,
    )
    assert builder.target_matches_backend(raw_target) is True
    builder.make(data={'temperature': 42.84})
    assert len(created) == 1
    assert created[0]['panels'][0]['targets'] == [expected_target]


def test_grafana_influxdb2_persists_annotation_only_updates():
    """
    Verify annotation-only changes are saved to Grafana.
    """
    from kotori.daq.graphing.grafana.dashboard import (
        GrafanaDashboardBuilder,
        GrafanaDashboardModel,
    )
    from kotori.daq.model import TimeseriesDatabaseType

    created = []

    class FakeGrafanaApi:
        def ensure_instant_folder(self):
            return {'id': 1}

        def get_dashboard(self, name):
            return {
                'schemaVersion': 16,
                'panels': [{
                    'id': 1,
                    'title': 'sensors',
                    'targets': [{
                        'alias': 'temperature',
                        'measurement': 'sensors',
                        'rawQuery': True,
                        'query': 'import "influxdata/influxdb/schema"\nfrom(bucket: "bucket")',
                    }],
                }],
                'annotations': {'list': [{
                    'datasource': 'ds',
                    'name': 'Events events',
                    'query': 'SELECT * FROM "events" WHERE $timeFilter',
                }]},
            }

        def create_dashboard(self, dashboard, name=None):
            created.append(dashboard.dashboard_data)

    model = GrafanaDashboardModel(
        name='test',
        title='test',
        datasource='ds',
        database_type=TimeseriesDatabaseType.INFLUXDB2,
        database_name='bucket',
        measurement_sensors='sensors',
        measurement_events='events',
    )
    builder = GrafanaDashboardBuilder(
        grafana_api=FakeGrafanaApi(),
        channel=Munch(realm='realm'),
        topology=Munch(),
        model=model,
    )
    builder.make(data={'temperature': 42.84})
    assert len(created) == 1
    annotation = created[0]['annotations']['list'][0]
    assert 'from(bucket: "bucket")' in annotation['query']


def test_influxdb2_lazy_api_facades_and_close():
    """
    Verify API facades are lazily created, replaceable, and the client can be closed.
    """
    from influxdb_client.client.write_api import SYNCHRONOUS
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    calls = []

    class FakeClient:
        write = object()
        query = object()
        buckets = object()

        def write_api(self, write_options=None):
            calls.append(('write_api', write_options))
            return self.write

        def query_api(self):
            calls.append(('query_api',))
            return self.query

        def buckets_api(self):
            calls.append(('buckets_api',))
            return self.buckets

        def close(self):
            calls.append(('close',))

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter._write_api = None
    adapter._query_api = None
    adapter._buckets_api = None
    adapter.client = FakeClient()

    assert adapter.write_api is adapter.client.write
    assert adapter.write_api is adapter.client.write
    assert adapter.query_api is adapter.client.query
    assert adapter.query_api is adapter.client.query
    assert adapter.buckets_api is adapter.client.buckets
    assert adapter.buckets_api is adapter.client.buckets
    assert calls == [
        ('write_api', SYNCHRONOUS),
        ('query_api',),
        ('buckets_api',),
    ]

    replacement = object()
    adapter.write_api = replacement
    assert adapter.write_api is replacement
    adapter.query_api = replacement
    assert adapter.query_api is replacement
    adapter.buckets_api = replacement
    assert adapter.buckets_api is replacement

    adapter.close()
    assert calls[-1] == ('close',)


def test_influxdb2_write_accepts_dict_and_rejects_other_types():
    """
    Verify writes accept dictionaries and reject unsupported payload types.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    calls = []
    adapter.write_single = lambda meta, data: calls.append(data) or True

    assert adapter.write(Munch(database='bucket'), {'temperature': 42.84}) is True
    assert calls == [{'temperature': 42.84}]
    with pytest.raises(TypeError, match='not accepted'):
        adapter.write(Munch(database='bucket'), 'invalid')


def test_influxdb2_bulk_write_success_and_multiple_errors():
    """
    Verify successful bulk writes and reporting of the first of multiple errors.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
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


def test_influxdb2_write_single_format_error_is_raised():
    """
    Verify malformed readings report and re-raise formatting errors.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    meta = Munch(database='bucket', measurement='sensors')
    with pytest.raises(AssertionError, match='not a dictionary'):
        adapter.write_single(meta, 'invalid')


def test_influxdb2_write_single_propagates_connection_error():
    """
    Verify connection errors are logged and propagated by write_single.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.host_uri = 'http://localhost:8086'
    meta = Munch(database='bucket', measurement='sensors')

    def write_chunk(meta, chunk):
        raise RequestsConnectionError('Connection failed')

    adapter.write_chunk = write_chunk
    with pytest.raises(RequestsConnectionError, match='Connection failed'):
        adapter.write_single(meta, {'temperature': 42.84})


def test_influxdb2_write_single_propagates_other_errors():
    """
    Verify non-bucket errors are propagated without retrying.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    meta = Munch(database='bucket', measurement='sensors')

    def write_chunk(meta, chunk):
        raise ApiException(status=500, reason='Internal error')

    adapter.write_chunk = write_chunk
    with pytest.raises(ApiException) as excinfo:
        adapter.write_single(meta, {'temperature': 42.84})
    assert excinfo.value.status == 500


def test_influxdb2_is_bucket_not_found_error():
    """
    Verify bucket-not-found detection handles status codes and response bodies.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    bytes_error = ApiException(status=500)
    bytes_error.body = b'bucket not found'
    text_error = ApiException(status=500)
    text_error.body = 'organization not found'

    for error, expected in [
        (ApiException(status=404), True),
        (Exception('bucket not found'), True),
        (Exception('Bucket "foo" NOT FOUND'), True),
        (bytes_error, True),
        (text_error, False),
        (Exception('write failed'), False),
    ]:
        assert InfluxDB2Adapter.is_bucket_not_found_error(error) is expected


def test_influxdb2_create_bucket_uses_org_org_id_and_handles_conflicts():
    """
    Verify bucket creation passes organization details and ignores conflicts.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    calls = []

    class FakeBucketsApi:
        def create_bucket(self, **kwargs):
            calls.append(kwargs)

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.org = 'kotori'
    adapter.buckets_api = FakeBucketsApi()
    adapter.create_bucket('bucket')
    assert calls == [{'bucket_name': 'bucket', 'org': 'kotori'}]

    adapter.org = ''
    adapter.org_id = 'org-id'
    adapter.create_bucket('bucket')
    assert calls[-1] == {'bucket_name': 'bucket', 'org_id': 'org-id'}

    adapter.org = ''
    adapter.org_id = None
    adapter.create_bucket('bucket')
    assert calls[-1] == {'bucket_name': 'bucket'}

    class ConflictBucketsApi:
        def create_bucket(self, **kwargs):
            raise ApiException(status=409, reason='Conflict')

    adapter.buckets_api = ConflictBucketsApi()
    adapter.create_bucket('bucket')

    class Conflict422BucketsApi:
        def create_bucket(self, **kwargs):
            error = ApiException(status=422, reason='Unprocessable Entity')
            error.headers = {'X-Platform-Error-Code': 'conflict'}
            raise error

    adapter.buckets_api = Conflict422BucketsApi()
    adapter.create_bucket('bucket')

    class Other422BucketsApi:
        def create_bucket(self, **kwargs):
            error = ApiException(status=422, reason='Unprocessable Entity')
            error.headers = {'X-Platform-Error-Code': 'unprocessable'}
            raise error

    adapter.buckets_api = Other422BucketsApi()
    with pytest.raises(ApiException) as excinfo:
        adapter.create_bucket('bucket')
    assert excinfo.value.status == 422

    class ErrorBucketsApi:
        def create_bucket(self, **kwargs):
            raise ApiException(status=500, reason='Internal error')

    adapter.buckets_api = ErrorBucketsApi()
    with pytest.raises(ApiException) as excinfo:
        adapter.create_bucket('bucket')
    assert excinfo.value.status == 500


def test_influxdb2_normalize_timestamp_defaults_and_unknown_precision():
    """
    Verify default millisecond normalization and rejection of unknown precisions.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    assert InfluxDB2Adapter.normalize_timestamp(1583810982123, None) == \
        datetime(2020, 3, 10, 3, 29, 42, 123000, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match='Unknown timestamp precision'):
        InfluxDB2Adapter.normalize_timestamp(1583810982, 'fs')


def test_influxdb2_format_point_without_timestamp():
    """
    Verify points without timestamps omit the timestamp from line protocol.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    point = adapter.format_point({
        'measurement': 'sensors',
        'fields': {'temperature': 42.84},
    })
    assert point.to_line_protocol().startswith('sensors temperature=42.84')


def test_influxdb2_write_chunk_uses_meta_bucket_and_fallback():
    """
    Verify write_chunk writes points and tracks buckets using metadata fallback.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    calls = []

    class FakeWriteApi:
        def write(self, bucket, record):
            calls.append((bucket, record))

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter._write_api = FakeWriteApi()
    adapter.databases_written_once = set()
    adapter.database = 'default-bucket'
    adapter.bucket = 'fallback-bucket'

    chunk = {'measurement': 'sensors', 'tags': {}, 'fields': {'temperature': 42.84}}
    assert adapter.write_chunk(Munch(database='meta-bucket'), chunk) is True
    assert calls[0][0] == 'meta-bucket'
    assert calls[0][1].to_line_protocol().startswith('sensors temperature=42.84')

    assert adapter.write_chunk(Munch(database=None), chunk) is True
    assert calls[1][0] == 'default-bucket'
    adapter.database = None
    assert adapter.write_chunk(Munch(database=None), chunk) is True
    assert calls[2][0] == 'fallback-bucket'
    assert adapter.databases_written_once == {'meta-bucket', 'default-bucket', 'fallback-bucket'}


def test_influxdb2_write_chunk_skips_chunk_without_fields():
    """
    Verify chunks with only null fields are not reported as stored.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    calls = []

    class FakeWriteApi:
        def write(self, bucket, record):
            calls.append((bucket, record))

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter._write_api = FakeWriteApi()
    adapter.databases_written_once = set()
    adapter.database = 'bucket'
    meta = Munch(database='bucket', measurement='sensors')

    assert adapter.write(meta, {'temperature': None}) is False
    assert calls == []
    assert adapter.databases_written_once == set()


def test_influxdb2_query_delegates_to_query_api():
    """
    Verify query calls the Flux query API and converts its tables.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    class FakeRecord:
        values = {
            '_time': datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc),
            'temperature': 25.26,
        }

    class FakeTable:
        records = [FakeRecord()]

    calls = []

    class FakeQueryApi:
        def query(self, expression):
            calls.append(expression)
            return [FakeTable()]

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.query_api = FakeQueryApi()
    records = adapter.query('from(bucket: "bucket")')
    assert calls == ['from(bucket: "bucket")']
    assert len(records) == 1
    assert records[0]['temperature'] == 25.26


def test_influxdb2_query_csv_preserves_nanosecond_timestamps():
    """
    Verify annotated Flux CSV parsing preserves distinct nanosecond timestamps.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    rows = [
        ['#datatype', 'string', 'long', 'dateTime:RFC3339Nano', 'double', 'double', 'string'],
        ['#group', 'false', 'false', 'false', 'false', 'false', 'true'],
        ['#default', '_result', '', '', '', '', ''],
        ['', 'result', 'table', '_time', 'temperature', 'humidity', 'location'],
        ['', '_result', '0', '2020-03-10T03:29:42.123456789Z', '25.26', '51.8', 'balcony'],
        ['', '_result', '1', '2020-03-10T03:29:42.123456790Z', '25.27', '51.9', 'balcony'],
    ]
    calls = []

    class FakeQueryApi:
        def query_csv(self, expression, dialect=None):
            calls.append((expression, dialect))
            return rows

    adapter = InfluxDB2Adapter.__new__(InfluxDB2Adapter)
    adapter.query_api = FakeQueryApi()
    records = adapter.query('from(bucket: "bucket")')
    assert calls[0][0] == 'from(bucket: "bucket")'
    assert calls[0][1].date_time_format == 'RFC3339Nano'
    assert len(records) == 2
    assert records[0]['time'] == '2020-03-10T03:29:42.123456789Z'
    assert records[1]['time'] == '2020-03-10T03:29:42.123456790Z'
    assert records[0]['temperature'] == 25.26
    assert records[0]['location'] == 'balcony'


def test_grafana_api_updates_existing_datasource():
    """
    Verify duplicate datasource creation reconciles the existing datasource.
    """
    from grafana_api_client import GrafanaClientError
    from kotori.daq.graphing.grafana.api import GrafanaApi

    class FakeDatasources:
        def get(self):
            return [{
                'id': 7,
                'uid': 'datasource-uid',
                'orgId': 1,
                'name': 'bucket',
                'type': 'influxdb',
                'access': 'proxy',
                'url': 'http://influx1:8086/',
                'database': 'bucket',
                'user': 'root',
                'jsonData': {'version': 'InfluxQL'},
            }]

        def create(self, **data):
            raise GrafanaClientError('Client Error 409: Data source with same name already exists')

    class FakeGrafanaClient:
        def __init__(self):
            self.datasources = FakeDatasources()
            self.calls = []

        def make_raw_request(self, method, endpoint, payload):
            self.calls.append((method, endpoint, payload))
            return {'message': 'Datasource updated'}

    api = GrafanaApi.__new__(GrafanaApi)
    api.grafana_client = FakeGrafanaClient()
    api.create_datasource('bucket', {
        'type': 'influxdb',
        'url': 'http://influx2:8086/',
        'jsonData': {'version': 'Flux', 'organization': 'kotori'},
        'secureJsonData': {'token': 'secret-token'},
    })
    method, endpoint, payload = api.grafana_client.calls[0]
    assert method == 'put'
    assert endpoint == 'datasources/uid/datasource-uid'
    assert payload['id'] == 7
    assert payload['uid'] == 'datasource-uid'
    assert payload['url'] == 'http://influx2:8086/'
    assert payload['jsonData']['version'] == 'Flux'
    assert payload['secureJsonData']['token'] == 'secret-token'
    assert payload['database'] == ''


def test_influxdb2_query_csv_raises_flux_query_error():
    """
    Verify Flux error rows raise FluxQueryException instead of becoming records.
    """
    from influxdb_client.client.flux_csv_parser import FluxQueryException
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    rows = [
        ['', 'error', 'reference'],
        ['', 'runtime error', '123'],
    ]
    with pytest.raises(FluxQueryException) as excinfo:
        InfluxDB2Adapter.parse_query_csv(rows)
    assert excinfo.value.message == 'runtime error'
    assert excinfo.value.reference == '123'


def test_grafana_api_updates_existing_datasource_legacy_endpoint():
    """
    Verify Grafana 7.x datasource updates fall back to the numeric ID endpoint.
    """
    from grafana_api_client import GrafanaClientError
    from kotori.daq.graphing.grafana.api import GrafanaApi

    class FakeDatasources:
        def get(self):
            return [{
                'id': 7,
                'uid': 'datasource-uid',
                'name': 'bucket',
                'type': 'influxdb',
                'access': 'proxy',
                'url': 'http://influx1:8086/',
            }]

        def create(self, **data):
            raise GrafanaClientError('Client Error 409: data source with the same name already exists')

    class FakeGrafanaClient:
        def __init__(self):
            self.datasources = FakeDatasources()
            self.calls = []

        def make_raw_request(self, method, endpoint, payload):
            self.calls.append((method, endpoint, payload))
            if endpoint.startswith('datasources/uid/'):
                raise GrafanaClientError('Client Error 404: Not found')
            return {'message': 'Datasource updated'}

    api = GrafanaApi.__new__(GrafanaApi)
    api.grafana_client = FakeGrafanaClient()
    api.create_datasource('bucket', {
        'type': 'influxdb',
        'url': 'http://influx2:8086/',
        'jsonData': {'version': 'Flux'},
        'secureJsonData': {'token': 'secret-token'},
    })
    assert api.grafana_client.calls[0][1] == 'datasources/uid/datasource-uid'
    assert api.grafana_client.calls[1][0] == 'put'
    assert api.grafana_client.calls[1][1] == 'datasources/7'
    assert api.grafana_client.calls[1][2]['url'] == 'http://influx2:8086/'


def test_influxdb2_convert_query_result_handles_flux_variants():
    """
    Verify conversion handles empty input, list tables, and long-format records.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    assert InfluxDB2Adapter.convert_query_result(None) == []
    assert InfluxDB2Adapter.convert_query_result([]) == []

    timestamp = datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc)
    records = InfluxDB2Adapter.convert_query_result([
        [
            {
                'result': '_result',
                'table': 0,
                '_start': timestamp,
                '_stop': timestamp,
                '_time': timestamp,
                '_field': 'temperature',
                '_value': 25.26,
                'location': 'balcony',
            },
            {
                '_time': None,
                'temperature': 42.84,
            },
            object(),
        ],
    ])
    assert records[0] == {
        'time': timestamp,
        'temperature': 25.26,
        'location': 'balcony',
    }
    assert records[1] == {'temperature': 42.84}
    assert records[2] == {}


def test_influxdb2_get_tags():
    """
    Verify tags are projected from topology metadata.
    """
    from kotori.daq.storage.influx2 import InfluxDB2Adapter

    assert InfluxDB2Adapter.get_tags({'gateway': 'area42', 'node': 'node1', 'temperature': 42.84}) == \
        {'gateway': 'area42', 'node': 'node1'}


def test_flux_helpers_cover_all_timestamp_types():
    """
    Verify Flux timestamp formatting accepts strings, datetimes, Arrow, and dates.
    """
    import arrow

    from kotori.io.protocol.influx2 import format_flux_timestamp

    assert format_flux_timestamp('2020-03-10T04:29:42+01:00') == '2020-03-10T03:29:42Z'
    assert format_flux_timestamp(datetime(2020, 3, 10, 3, 29, 42)) == '2020-03-10T03:29:42Z'
    assert format_flux_timestamp(datetime(2020, 3, 10, 3, 29, 42, tzinfo=timezone.utc)) == \
        '2020-03-10T03:29:42Z'
    assert format_flux_timestamp(arrow.get('2020-03-10T04:29:42+01:00')) == '2020-03-10T03:29:42Z'
    assert format_flux_timestamp(date(2020, 3, 10)) == '2020-03-10T00:00:00Z'


def test_flux_filter_variants_and_tags():
    """
    Verify Flux predicates handle optional filters, tags, and empty input.
    """
    from kotori.io.protocol.influx2 import (
        build_flux_annotation_query,
        build_flux_export_query,
        build_flux_dashboard_query,
        build_flux_filter,
        quote_flux_string,
    )

    from kotori.io.protocol.influx2 import format_flux_stop_timestamp

    assert quote_flux_string('a"b\\c') == '"a\\"b\\\\c"'
    assert quote_flux_string('${r._field}') == '"\\${r._field}"'
    assert quote_flux_string('温度') == '"温度"'
    assert quote_flux_string('\b\f') == '"\\x08\\x0c"'
    assert format_flux_stop_timestamp(datetime(2020, 3, 10, 23, 59, 59)) == \
        '2020-03-10T23:59:59.000000001Z'
    assert format_flux_stop_timestamp(datetime(2020, 3, 10, 23, 59, 59, 123456)) == \
        '2020-03-10T23:59:59.123456001Z'
    assert format_flux_stop_timestamp(datetime(2020, 3, 10, 23, 59, 59, 999999)) == \
        '2020-03-10T23:59:59.999999001Z'
    assert build_flux_filter() == 'true'
    assert build_flux_filter(measurement='sensors') == 'r._measurement == "sensors"'
    assert build_flux_filter(fieldname='temperature') == 'r._field == "temperature"'
    assert build_flux_filter(
        measurement='sensors',
        fieldname='temperature',
        tags={'location': 'balcony', 'sensor': 'a"b'},
    ) == (
        'r._measurement == "sensors" and r._field == "temperature" '
        'and r["location"] == "balcony" and r["sensor"] == "a\\"b"'
    )

    export_query = build_flux_export_query(
        bucket='bucket',
        measurement='sensors',
        time_begin=datetime(2020, 3, 10, 0, 0),
        time_end=datetime(2020, 3, 10, 23, 59, 59),
        tags={'location': 'balcony'},
    )
    assert 'r["location"] == "balcony"' in export_query
    assert 'pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")' in export_query

    dashboard_query = build_flux_dashboard_query(
        bucket='bucket',
        measurement='sensors',
        fieldname='temperature',
        tags={'location': 'balcony'},
    )
    assert 'r["location"] == "balcony"' in dashboard_query
    assert 'aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)' in dashboard_query

    annotation_query = build_flux_annotation_query(
        bucket='bucket',
        measurement='events',
        tags={'location': 'balcony'},
    )
    assert 'r._measurement == "events"' in annotation_query
    assert 'r["location"] == "balcony"' in annotation_query
    assert 'r._field ==' not in annotation_query
    assert 'aggregateWindow' not in annotation_query
    assert 'pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")' in annotation_query


def test_flux_query_transformer_default_range_and_escaping():
    """
    Verify Flux export queries default to a recent range and escape identifiers.
    """
    from kotori.io.protocol.influx2 import QueryTransformer

    result = QueryTransformer.transform(Munch(database='my "bucket"', measurement='m\\1'))
    expression = result['expression']
    assert 'from(bucket: "my \\"bucket\\"")' in expression
    assert 'r._measurement == "m\\\\1"' in expression
    assert 'range(start: ' in expression
    assert result['time_begin'] is not None
    assert result['time_end'] is not None
