# -*- coding: utf-8 -*-
# (c) 2020-2023 Andreas Motl <andreas@getkotori.org>
import os
import json
import logging
import random
import string
import sys
import time
import typing as t
from collections import OrderedDict
from datetime import datetime, timezone

import pytest
import requests
from crate import client as cratedb_client
from crate.client.exceptions import ProgrammingError
from influxdb import InfluxDBClient
from influxdb.exceptions import InfluxDBClientError
from influxdb_client import InfluxDBClient as InfluxDB2Client
from influxdb_client.rest import ApiException as InfluxDB2ApiException
from pyinfluxql import Query
from grafana_api_client import GrafanaClient, GrafanaClientError
from twisted.internet import defer, reactor
from twisted.internet.task import deferLater

import kotori
from kotori.daq.graphing.grafana.manager import GrafanaManager
from kotori.daq.model import TimeseriesDatabaseType

logger = logging.getLogger(__name__)

# Upper bound for waiting on asynchronous data processing in integration tests.
PROCESS_TIMEOUT = 5.0
PROCESS_POLL_INTERVAL = 0.05


def boot_kotori(config):
    options = {
        '--config': config,
        '--debug': True,
        '--debug_io': True,
        '--debug_mqtt': True,
        '--debug_influx': True,
    }
    loader = kotori.boot(options)
    return loader


class GrafanaWrapper:

    def __init__(self, settings):
        self.settings = settings
        self.client = self.get_client()

    def get_client(self):
        return GrafanaClient((self.settings.grafana_username, self.settings.grafana_password), host='localhost', port=3000)

    def get_datasource_names(self):
        names = []
        for datasource in self.client.datasources.get():
            names.append(datasource['name'])
        return names

    def get_dashboard_titles(self):
        titles = []
        for dashboard in self.client.search():
            titles.append(dashboard["title"])
        return titles

    def find_dashboard_by_name(self, name):
        dashboards = self.client.search()
        for dashboard in dashboards:
            if dashboard["title"] == name:
                dashboard_uid = dashboard["uid"]
                dashboard = self.client.dashboards.uid[dashboard_uid].get()
                return dashboard["dashboard"]
        raise KeyError(f"Unable to find dashboard '{name}'")

    def get_dashboard_by_name(self, name_or_uid):
        return self.find_dashboard_by_name(name=name_or_uid)

    def get_dashboard_by_uid(self, uid):
        try:
            dashboard = self.client.dashboards.uid[uid].get()
            return dashboard["dashboard"]
        except GrafanaClientError as ex:
            if '404' in str(ex):
                raise KeyError(f"Unable to find dashboard with uid={uid}")
            else:
                raise

    def get_panels(self, dashboard_name):
        dashboard = self.get_dashboard_by_name(dashboard_name)
        return dashboard['rows'][0]['panels']

    def get_field_names(self, dashboard_name, panel_index):
        panels = self.get_panels(dashboard_name)
        field_names = sorted(map(lambda x: x["fields"][0]["name"], panels[panel_index]['targets']))
        return field_names

    def reset(self, machinery=None, dbtype: TimeseriesDatabaseType = TimeseriesDatabaseType.INFLUXDB1):
        """
        Delete Grafana datasources and dashboards, and reset manager key caches.
        """

        if dbtype is TimeseriesDatabaseType.CRATEDB:
            database = self.settings.cratedb_database
            databases = getattr(self.settings, "cratedb_databases", [])
            dashboards = self.settings.grafana2_dashboards
        elif dbtype is TimeseriesDatabaseType.INFLUXDB1:
            database = self.settings.influx_database
            databases = getattr(self.settings, "influx_databases", [])
            dashboards = self.settings.grafana_dashboards
        elif dbtype is TimeseriesDatabaseType.INFLUXDB2:
            database = self.settings.influxdb2_database
            databases = getattr(self.settings, "influxdb2_databases", [])
            dashboards = self.settings.grafana3_dashboards
        elif dbtype is TimeseriesDatabaseType.INFLUXDB3:
            database = self.settings.influxdb3_database
            databases = getattr(self.settings, "influxdb3_databases", [])
            dashboards = self.settings.grafana4_dashboards
        else:
            raise ValueError(f"Unknown database type: {dbtype}")

        logger.info('Grafana: Resetting artefacts')

        datasource_names = {self.settings.influx_database, database}
        datasource_names.update(getattr(self.settings, "influx_databases", []))
        datasource_names.update(databases)

        for datasource in self.client.datasources.get():
            datasource_name = datasource['name']
            logger.info(f"Attempt to delete datasource {datasource_name}")
            if datasource_name in datasource_names:
                # Delete by UID because Grafana 13 removed the legacy numeric ID endpoint.
                datasource_uid = datasource['uid']
                self.client.make_raw_request("delete", f"datasources/uid/{datasource_uid}", None)
                logger.info(f"Successfully deleted datasource {datasource_name}")


        for dashboard_name in dashboards:
            logger.info(f"Attempt to delete dashboard {dashboard_name}")
            try:
                dashboard = self.get_dashboard_by_name(dashboard_name)
                self.client.dashboards.uid[dashboard["uid"]].delete()
                logger.info(f"Successfully deleted dashboard {dashboard_name}")
            except (GrafanaClientError, KeyError) as ex:
                logger.warning(f"Unable to delete dashboard {dashboard_name}: {ex}")
                if '404' not in str(ex) and not isinstance(ex, KeyError):
                    raise

        # Find all `GrafanaManager` service instances and invoke `KeyCache.reset()` on them.
        machines = machinery if isinstance(machinery, (list, tuple)) else [machinery]
        for machine in machines:
            if machine is None:
                continue
            containers = list(machine.applications) + list(getattr(machine, 'vendor_services', []))
            for container in containers:
                for service in container.services:
                    for subservice in service.services:
                        if isinstance(subservice, GrafanaManager):
                            subservice.keycache.reset()

    def make_reset(self, dbtype: TimeseriesDatabaseType = TimeseriesDatabaseType.INFLUXDB1):
        """
        Create a pytest fixture that resets Grafana artefacts and key caches.
        """

        @pytest.fixture(scope="function")
        def resetfun(machinery, machinery_cratedb):
            """
            Fixture to delete the Grafana datasource and dashboard.
            """
            self.reset([machinery, machinery_cratedb], dbtype=dbtype)

        return resetfun


class InfluxWrapper:

    def __init__(self, database, measurement):
        self.database = database
        self.measurement = measurement
        self.client = self.get_client()
        self.create = None
        self.reset = None

    def get_client(self):
        # TODO: Get configuration parameters from .ini file or from runtime application.
        influx_client = InfluxDBClient(
            host='localhost',
            database=self.database,
            timeout=2)
        return influx_client

    def query(self):
        logger.info('InfluxDB: Querying database')
        expression = Query('*').from_(self.measurement) # .where(time__gte=time_begin, time__lte=time_end, **tags)
        result = self.client.query(str(expression))
        return result

    def get_record(self, index=None):
        result = self.query()

        # One measurement?
        assert len(result) == 1, "No data in database: len(result) = {}".format(len(result))

        # One record.
        records = list(result[self.measurement])
        assert len(records) >= 1

        # Check record.
        record = records[index]

        return record

    def get_first_record(self):
        return self.get_record(index=0)

    def wait_for_record(self, index=0, timeout=PROCESS_TIMEOUT):
        """Wait until the measurement contains a complete record, then return it."""
        def fetch():
            record = self.get_record(index=index)
            # InfluxDB can expose partially written field sets to concurrent queries.
            assert all(value is not None for value in record.values()), "Incomplete record"
            return record

        return wait_for(fetch, timeout=timeout)

    def wait_for_record_count(self, count, timeout=PROCESS_TIMEOUT, require_complete=True):
        """Wait until the measurement contains ``count`` records, then return them."""
        def fetch():
            result = self.query()
            assert len(result) == 1, "No data in database: len(result) = {}".format(len(result))
            records = list(result[self.measurement])
            assert len(records) == count, "Expected {} records, found {}".format(count, len(records))
            if require_complete:
                assert all(
                    value is not None for record in records for value in record.values()
                ), "Incomplete records"
            return records

        return wait_for(fetch, timeout=timeout)

    def make_create_db(self):
        @pytest.fixture(scope="package")
        def create():
            logger.info('InfluxDB: Creating database')
            #self.client.drop_database(self.database)
            self.client.create_database(self.database)
        return create

    def make_reset_measurement(self):

        @pytest.fixture(scope="function")
        def reset_measurement():
            logger.info('InfluxDB: Resetting database')
            # Clear out the database.
            influx = InfluxWrapper(database=self.database, measurement=self.measurement)
            try:
                influx.client.delete_series(self.database, measurement=self.measurement)
            except InfluxDBClientError as ex:
                if "database not found" not in str(ex):
                    raise

        return reset_measurement


class InfluxDB2Wrapper:
    """
    Utilities for testing with InfluxDB 2.x.
    """

    def __init__(self, database, measurement, url='http://localhost:8087',
                 token='kotori-test-token', org='kotori'):
        self.database = database
        self.measurement = measurement
        self.url = url
        self.token = token
        self.org = org
        self.client = self.get_client()
        self.create = None
        self.reset = None

    def get_client(self):
        return InfluxDB2Client(
            url=self.url,
            token=self.token,
            org=self.org,
            timeout=2000,
        )

    def query(self):
        """
        Query InfluxDB 2.x and return records in the classic shape.
        """
        logger.info('InfluxDB 2.x: Querying database')
        expression = (
            f'from(bucket: "{self.database}") '
            '|> range(start: 1970-01-01T00:00:00Z) '
            f'|> filter(fn: (r) => r._measurement == "{self.measurement}") '
            '|> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")'
        )
        tables = self.client.query_api().query(expression, org=self.org)
        records = []
        for table in tables:
            for record in table.records:
                values = record.values
                item = OrderedDict()
                time_value = values.get("_time")
                if time_value is not None:
                    if time_value.tzinfo is None:
                        time_value = time_value.replace(tzinfo=timezone.utc)
                    item["time"] = time_value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
                for key, value in values.items():
                    if key in ("result", "table", "_start", "_stop", "_time", "_measurement", "_field", "_value"):
                        continue
                    if key.startswith("_"):
                        continue
                    item[key] = value
                records.append(item)
        return records

    def get_record(self, index=None):
        records = self.query()
        assert len(records) >= 1, "No data in database: len(records) = {}".format(len(records))
        return records[index]

    def get_first_record(self):
        return self.get_record(index=0)

    def wait_for_record(self, index=0, timeout=PROCESS_TIMEOUT):
        """Wait until the measurement contains a complete record, then return it."""
        def fetch():
            record = self.get_record(index=index)
            assert all(value is not None for value in record.values()), "Incomplete record"
            return record

        return wait_for(fetch, timeout=timeout)

    def wait_for_record_count(self, count, timeout=PROCESS_TIMEOUT, require_complete=True):
        """Wait until the measurement contains ``count`` records, then return them."""
        def fetch():
            records = self.query()
            assert len(records) == count, "Expected {} records, found {}".format(count, len(records))
            if require_complete:
                assert all(
                    value is not None for record in records for value in record.values()
                ), "Incomplete records"
            return records

        return wait_for(fetch, timeout=timeout)

    def make_create_db(self):
        """
        Support fixture for test suite setup: Ensure the test bucket exists.
        """
        @pytest.fixture(scope="package")
        def create():
            logger.info('InfluxDB 2.x: Creating bucket')
            buckets_api = self.client.buckets_api()
            if buckets_api.find_bucket_by_name(self.database) is None:
                buckets_api.create_bucket(bucket_name=self.database, org=self.org)
        return create

    def make_reset_measurement(self):
        """
        Support fixture for test suite setup: Delete measurement data.
        """
        @pytest.fixture(scope="function")
        def reset_measurement():
            logger.info('InfluxDB 2.x: Resetting measurement')
            try:
                self.client.delete_api().delete(
                    start=datetime(1970, 1, 1, tzinfo=timezone.utc),
                    stop=datetime(2100, 1, 1, tzinfo=timezone.utc),
                    predicate=f'_measurement="{self.measurement}"',
                    bucket=self.database,
                    org=self.org,
                )
            except InfluxDB2ApiException as ex:
                if getattr(ex, "status", None) != 404:
                    raise

        return reset_measurement


class InfluxDB3Wrapper:
    """
    Utilities for testing with InfluxDB 3.x.
    """

    def __init__(self, database, measurement, url='http://localhost:8183', token=''):
        self.database = database
        self.measurement = measurement
        self.url = url.rstrip('/')
        self.token = token
        self.session = requests.Session()
        if token:
            self.session.headers['Authorization'] = f'Bearer {token}'

    def query(self):
        """
        Query InfluxDB 3.x with SQL and return records in the classic shape.
        """
        logger.info('InfluxDB 3.x: Querying database')
        response = self.session.get(
            f'{self.url}/api/v3/query_sql',
            params={
                'db': self.database,
                'q': f'SELECT * FROM "{self.measurement}"',
                'format': 'json',
            },
            timeout=5,
        )
        if response.status_code == 404 or (
                response.status_code == 400 and 'not found' in response.text.lower()):
            return []
        response.raise_for_status()
        from kotori.daq.storage.influx3 import InfluxDB3Adapter

        rows = response.json()
        records = []
        for row in rows:
            item = OrderedDict()
            if 'time' in row:
                item['time'] = InfluxDB3Adapter.normalize_query_time(row['time'])
            for key, value in row.items():
                if key == 'time':
                    continue
                item[key] = value
            records.append(item)
        return records

    def get_record(self, index=None):
        records = self.query()
        assert len(records) >= 1, "No data in database: len(records) = {}".format(len(records))
        return records[index]

    def get_first_record(self):
        return self.get_record(index=0)

    def wait_for_record(self, index=0, timeout=PROCESS_TIMEOUT):
        """Wait until the table contains a complete record, then return it."""
        def fetch():
            record = self.get_record(index=index)
            assert all(value is not None for value in record.values()), "Incomplete record"
            return record

        return wait_for(fetch, timeout=timeout)

    def wait_for_record_count(self, count, timeout=PROCESS_TIMEOUT, require_complete=True):
        """Wait until the table contains ``count`` records, then return them."""
        def fetch():
            records = self.query()
            assert len(records) == count, "Expected {} records, found {}".format(count, len(records))
            if require_complete:
                assert all(
                    value is not None for record in records for value in record.values()
                ), "Incomplete records"
            return records

        return wait_for(fetch, timeout=timeout)

    def make_create_db(self):
        """
        Support fixture for test suite setup: Ensure the test database exists.
        """
        @pytest.fixture(scope="package")
        def create():
            logger.info('InfluxDB 3.x: Creating database')
            response = self.session.post(
                f'{self.url}/api/v3/configure/database',
                json={'db': self.database},
                timeout=5,
            )
            if response.status_code not in (200, 201, 409):
                response.raise_for_status()
        return create

    def make_reset_measurement(self):
        """
        Support fixture for test suite setup: Delete the measurement table.
        """
        @pytest.fixture(scope="function")
        def reset_measurement():
            logger.info('InfluxDB 3.x: Resetting database')
            response = self.session.delete(
                f'{self.url}/api/v3/configure/table',
                params={
                    'db': self.database,
                    'table': self.measurement,
                    'hard_delete_at': 'now',
                },
                timeout=5,
            )
            if response.status_code not in (200, 204, 404):
                response.raise_for_status()

        return reset_measurement


class CrateDBWrapper:
    """
    Utilities for testing with CrateDB.

    Those helper functions are mostly used for test layer setup/teardown purposes.
    """

    def __init__(self, database, measurement):
        self.database = database
        self.measurement = measurement
        self.client = self.client_factory()
        self.create = None
        self.reset = None

    @staticmethod
    def client_factory():
        """
        Database client adapter factory.
        """
        # FIXME: Connectivity parameters are hardcoded.
        # TODO: Get configuration parameters from .ini file or from runtime application.
        return cratedb_client.connect(
            'localhost:4200',
            username="crate",
            pool_size=20,
            # TODO: Does configuring `timeout` actually work?
            timeout=2,
        )

    def get_tablename(self):
        """
        Provide table name per SensorWAN specification.
        """
        return f"{self.database}.{self.measurement}"

    def query(self):
        """
        Query CrateDB and respond with results in suitable shape.

        Make sure to synchronize data by using `REFRESH TABLE ...` before running
        the actual `SELECT` statement. This is applicable in test case scenarios.

        Response format::

            [
              {
                "time": ...,
                "tags": {"city": "berlin", "location": "balcony"},
                "fields": {"temperature": 42.42, "humidity": 84.84},
              },
              ...
            ]

        TODO: Refactor to / unify with `kotori.daq.storage.cratedb:CrateDBAdapter.query`.
        TODO: Add dict-based record retrieval as a row factory to `crate` library.
        """
        logger.info('CrateDB: Querying database')
        db_table = self.get_tablename()
        self.execute(f"REFRESH TABLE {db_table};")
        result = self.execute(f"SELECT * FROM {db_table};")
        cols = result["cols"]
        rows = result["rows"]
        records = []
        for row in rows:
            # Build a merged record from `tags` and `fields`.
            item = dict(zip(cols, row))
            record = OrderedDict()
            record.update({"time": item["time"]})
            record.update(item["tags"])
            record.update(item["fields"])
            records.append(record)
        return records

    def execute(self, expression):
        """
        Actually execute the database query, using a cursor.

        TODO: Use `kotori.daq.storage.cratedb:CrateDBAdapter.execute`.
        """
        cursor = self.client.cursor()
        cursor.execute(expression)
        result = cursor._result
        cursor.close()
        return result

    def get_record(self, index=None):
        """
        Convenience method for getting specific records.
        """
        records = self.query()

        # Check number of records.
        assert len(records) >= 1, "No data in database: len(result) = {}".format(len(records))

        # Pick and return requested record.
        return records[index]

    def get_first_record(self):
        """
        Convenience method for getting the first record.
        """
        return self.get_record(index=0)

    def wait_for_record(self, index=0, timeout=PROCESS_TIMEOUT):
        """Wait until the table contains a record, then return it."""
        return wait_for(lambda: self.get_record(index=index), timeout=timeout)

    def drop_table(self, tablename: str):
        """
        Drop the table on test suite teardown.
        """
        sql_ddl = f"DROP TABLE {tablename}"
        self.execute(sql_ddl)

    def make_create_db(self):
        """
        Support fixture for test suite setup: Creates the `database` entity.

        Attention: Creating a database is effectively a no-op with CrateDB, so
                   this is only here for symmetry reasons.
        """
        @pytest.fixture(scope="package")
        def create():
            # logger.info('CrateDB: Creating database')
            # self.client.drop_database(self.database)
            # self.client.create_database(self.database)
            pass
        return create

    def make_reset_measurement(self):
        """
        Support fixture for test suite setup: Make sure to start without existing tables.
        """

        @pytest.fixture(scope="function")
        def reset_measurement():
            logger.info('CrateDB: Resetting database')
            # Clear out the database table.
            try:
                self.drop_table(self.get_tablename())
            except ProgrammingError as ex:
                if "SchemaUnknownException" not in ex.message:
                    raise

        return reset_measurement


def sleep(secs):
    # https://gist.github.com/jhorman/891717
    return deferLater(reactor, secs, lambda: None)


def wait_for(predicate, timeout=PROCESS_TIMEOUT, interval=PROCESS_POLL_INTERVAL):
    """
    Poll ``predicate`` until it returns a truthy value or the timeout expires.

    Exceptions raised by the predicate are retried, so callers can pass regular
    assertion-based helpers to wait for asynchronous processing to finish.
    """
    @defer.inlineCallbacks
    def poll():
        deadline = time.monotonic() + timeout
        last_error = None
        while True:
            try:
                result = predicate()
            except Exception as ex:
                last_error = ex
            else:
                if result:
                    return result
                last_error = AssertionError(
                    "Timed out after {} seconds waiting for condition".format(timeout)
                )
            if time.monotonic() >= deadline:
                raise last_error
            yield sleep(interval)

    return poll()


def mqtt_json_sensor(topic, data):
    payload = json.dumps(data)
    return mqtt_sensor(topic, payload)


def encode_ndjson(data):
    return '\n'.join(json.dumps(item) for item in data)


def mqtt_ndjson_sensor(topic, data):
    return mqtt_sensor(topic, encode_ndjson(data))


def mqtt_sensor(topic, payload):

    logger.info('MQTT: Submitting reading')

    # When running on CI (GHA), run ``mosquitto_pub`` from Docker image.
    # https://stackoverflow.com/questions/24319662
    if os.environ.get("CI"):
        if sys.platform == "linux":
            mosquitto_pub = "docker run --rm --network=host eclipse-mosquitto:1.6 mosquitto_pub -h localhost"
        elif sys.platform == "darwin":
            mosquitto_pub = "docker run --rm eclipse-mosquitto:1.6 mosquitto_pub -h host.docker.internal"
        else:
            raise NotImplementedError("Invoking 'mosquitto_pub' through Docker on '{}' not supported yet".format(sys.platform))
    else:
        mosquitto_pub = "mosquitto_pub -h localhost"
    command = "{mosquitto_pub} -t '{topic}' -m '{payload}'".format(mosquitto_pub=mosquitto_pub, topic=topic, payload=payload)

    logger.info('Running command {}'.format(command))
    exitcode = os.system(command)
    if exitcode != 0:
        raise ChildProcessError("Invoking command failed: {command}. Exit code: {exitcode}".format(command=command, exitcode=exitcode))


def http_raw(topic, headers=None, json=None, data=None):
    uri = 'http://localhost:24642/api{}'.format(topic)
    logger.info('HTTP: Submitting raw request to {}'.format(uri))
    return requests.post(uri, headers=headers, json=json, data=data)


def http_json_sensor(path: str, data, port=24642):
    path = path.lstrip("/")
    uri = f'http://localhost:{port}/api/{path}'
    logger.info('HTTP: Submitting reading to {} using JSON'.format(uri))
    return requests.post(uri, json=data)


def http_ndjson_sensor(path: str, data, port=24642):
    path = path.lstrip("/")
    uri = f'http://localhost:{port}/api/{path}'
    logger.info('HTTP: Submitting readings to {} using NDJSON'.format(uri))
    return requests.post(uri, data=encode_ndjson(data), headers={'Content-Type': 'application/x-ndjson'})


def http_form_sensor(topic, data):
    uri = 'http://localhost:24642/api{}'.format(topic)
    logger.info('HTTP: Submitting reading to {} using x-www-form-urlencoded'.format(uri))
    return requests.post(uri, data=data)


def http_csv_sensor(topic, data):
    uri = 'http://localhost:24642/api{}'.format(topic)
    logger.info('HTTP: Submitting reading to {} using CSV'.format(uri))
    body = ''
    body += '## {}\n'.format(','.join(map(str, list(data.keys()))))
    body += '{}\n'.format(','.join(map(str, list(data.values()))))
    return requests.post(uri, data=body, headers={'Content-Type': 'text/csv'})


def http_get_data(path: str = None, format='csv', params=None, ts_from=None, ts_to=None, port=24642):
    path = path.lstrip("/")
    uri = f'http://localhost:{port}/api/{path}.{format}'
    logger.info('HTTP: Exporting data from {} using format "{}"'.format(uri, format))
    params = params or {}
    if ts_from:
        params["from"] = ts_from
    if ts_to:
        params["to"] = ts_to
    payload = requests.get(uri, params=params).content
    if format in ["csv", "txt", "json", "html"]:
        payload = payload.decode()
    return payload


def idgen(size=6, chars=string.ascii_uppercase + string.digits):
    """
    Generate a random alphanumeric identifier.

    - https://stackoverflow.com/questions/2257441/random-string-generation-with-upper-case-letters-and-digits/2257449#2257449
    """
    return ''.join(random.choice(chars) for _ in range(size))


def read_file(name: str) -> bytes:
    path = os.path.join(os.path.dirname(__file__), name)
    with open(path, mode="rb") as f:
        return f.read()


def read_jsonfile(name: str) -> t.Dict[str, t.Any]:
    return json.loads(read_file(name))
    path = os.path.join(os.path.dirname(__file__), name)
    with open(path, mode="r") as f:
        return json.load(f)
