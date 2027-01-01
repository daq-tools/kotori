# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import base64
from collections import OrderedDict
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal

import requests
from funcy import project
from munch import Munch
from twisted.logger import Logger
from influxdb_client import Dialect, InfluxDBClient, Point
from influxdb_client.client.flux_csv_parser import FluxQueryException
from influxdb_client.client.write_api import SYNCHRONOUS
from influxdb_client.rest import ApiException

from kotori.daq.storage.util import format_chunk

log = Logger()

FLUX_QUERY_DIALECT = Dialect(
    header=True,
    annotations=["datatype", "group", "default"],
    date_time_format="RFC3339Nano",
)


class InfluxDB2Adapter:
    """
    Kotori database backend adapter for InfluxDB 2.x.

    InfluxDB 2.x replaces databases with buckets and uses the
    token/org API. Kotori's ``database`` storage location maps to a bucket.
    """

    def __init__(self, settings=None, database=None):
        """
        Configure connectivity parameters and create InfluxDB client APIs.
        """
        settings = deepcopy(settings) or {}

        settings.setdefault("host", "localhost")
        settings.setdefault("port", "8086")
        settings["port"] = int(settings["port"])

        # InfluxDB 2.x accepts a complete URL. Also support the classic host/port
        # settings for convenience and backwards-compatible configuration snippets.
        if not settings.get("url"):
            scheme = settings.get("scheme", "http")
            settings["url"] = f"{scheme}://{settings['host']}:{settings['port']}"

        settings.setdefault("token", "")
        settings.setdefault("org", "")
        settings.setdefault("database", database)
        settings.setdefault("bucket", database)
        settings.setdefault("timeout", 10000)

        settings["timeout"] = int(float(settings["timeout"]))

        self.__dict__.update(**settings)

        # Bookkeeping for all buckets having been touched already.
        self.databases_written_once = set()

        # Lazily initialized InfluxDB API facades.
        self._write_api = None
        self._query_api = None
        self._buckets_api = None

        self.host_uri = self.url

        log.info("Storage target is {uri}", uri=self.host_uri)

        self.client = InfluxDBClient(
            url=self.url,
            token=self.token,
            org=self.org or getattr(self, "org_id", None) or None,
            timeout=self.timeout,
        )
        self.influx_client = self.client

    @property
    def write_api(self):
        if self._write_api is None:
            self._write_api = self.client.write_api(write_options=SYNCHRONOUS)
        return self._write_api

    @write_api.setter
    def write_api(self, value):
        self._write_api = value

    @property
    def query_api(self):
        if self._query_api is None:
            self._query_api = self.client.query_api()
        return self._query_api

    @query_api.setter
    def query_api(self, value):
        self._query_api = value

    @property
    def buckets_api(self):
        if self._buckets_api is None:
            self._buckets_api = self.client.buckets_api()
        return self._buckets_api

    @buckets_api.setter
    def buckets_api(self, value):
        self._buckets_api = value

    def close(self):
        """
        Close the underlying InfluxDB client.
        """
        self.client.close()

    def write(self, meta, data):
        """
        Write one reading or a bulk list of readings to InfluxDB.

        Args:
            meta: Storage metadata with measurement and database information.
            data: A reading dictionary or a list of reading dictionaries.

        Returns:
            True if all readings were stored successfully, False otherwise.

        Raises:
            TypeError: If data is neither a dictionary nor a list.
            Exception: The first malformed-reading error after attempting
                all readings in a bulk list.
        """
        if isinstance(data, dict):
            return self.write_single(meta, data)
        elif isinstance(data, list):
            results = []
            first_error = None
            for item in data:
                try:
                    results.append(self.write_single(meta, item))
                except (AssertionError, TypeError, ValueError, OverflowError) as ex:
                    # Invalid reading: record the error and continue with the rest.
                    if first_error is None:
                        first_error = ex
                    results.append(False)
            if first_error is not None:
                raise first_error
            return all(results)
        else:
            raise TypeError(f"Type of data {type(data)} not accepted")

    def write_single(self, meta, data):
        """
        Format ingress data chunk and store it into InfluxDB.
        """
        meta_copy = deepcopy(dict(meta))
        data_copy = deepcopy(data)

        try:
            chunk = format_chunk(meta, data)
        except Exception as ex:
            log.failure(
                "Could not format chunk (ex={ex_name}: {ex}): data={data}, meta={meta}",
                ex_name=ex.__class__.__name__,
                ex=ex,
                meta=meta_copy,
                data=data_copy,
            )
            raise

        try:
            return self.write_chunk(meta, chunk)

        except requests.exceptions.ConnectionError as ex:
            log.failure(
                "Problem connecting to InfluxDB at {uri}: {ex}", uri=self.host_uri, ex=ex
            )
            raise

        except Exception as ex:
            if self.is_bucket_not_found_error(ex):
                bucket = self.get_bucket(meta)
                log.info('Creating bucket "{bucket}"', bucket=bucket)
                self.create_bucket(bucket)
                # Attempt second write.
                return self.write_chunk(meta, chunk)
            raise

    @staticmethod
    def is_bucket_not_found_error(ex):
        """
        Check whether an InfluxDB API error indicates an unknown bucket.
        """
        status = getattr(ex, "status", None)
        body = getattr(ex, "body", None) or str(ex)
        if isinstance(body, bytes):
            body = body.decode("utf-8", errors="replace")
        message = str(body).lower()
        return status == 404 or ("bucket" in message and "not found" in message)

    @staticmethod
    def is_bucket_conflict_error(ex):
        """
        Check whether an InfluxDB API error indicates an existing bucket.
        """
        if getattr(ex, "status", None) == 409:
            return True
        headers = getattr(ex, "headers", None) or {}
        if hasattr(headers, "items"):
            headers = headers.items()
        for key, value in headers:
            if str(key).lower() == "x-platform-error-code" and str(value).lower() == "conflict":
                return True
        return False

    def create_bucket(self, bucket_name):
        """
        Create a bucket using the configured organization.
        """
        kwargs = {"bucket_name": bucket_name}
        if getattr(self, "org_id", None):
            kwargs["org_id"] = self.org_id
        elif self.org:
            kwargs["org"] = self.org
        try:
            self.buckets_api.create_bucket(**kwargs)
        except ApiException as ex:
            # Ignore concurrent creation attempts.
            if not self.is_bucket_conflict_error(ex):
                raise

    TIMESTAMP_PRECISION_FACTORS = {
        "s": 1_000_000_000,
        "ms": 1_000_000,
        "u": 1_000,
        "n": 1,
    }

    @staticmethod
    def normalize_timestamp(timestamp, time_precision=None):
        """
        Convert numeric epoch timestamps to timezone-aware UTC datetimes.
        """
        if not isinstance(timestamp, (int, float)):
            return timestamp

        factors_us = {
            "s": Decimal("1000000"),
            "ms": Decimal("1000"),
            "u": Decimal("1"),
            "n": Decimal("0.001"),
        }
        precision = time_precision or "ms"
        if precision not in factors_us:
            raise ValueError(f"Unknown timestamp precision: {precision}")

        timestamp_us = int(Decimal(str(timestamp)) * factors_us[precision])
        seconds, microseconds = divmod(timestamp_us, 1_000_000)
        return datetime.fromtimestamp(seconds, tz=timezone.utc).replace(microsecond=microseconds)

    def format_point(self, chunk):
        """
        Convert a Kotori data chunk into an InfluxDB ``Point``.
        """
        point = Point(chunk["measurement"])
        for key, value in chunk.get("tags", {}).items():
            point.tag(str(key), str(value))
        for key, value in chunk.get("fields", {}).items():
            point.field(str(key), value)
        if "time" in chunk:
            timestamp = chunk["time"]
            precision = chunk.get("time_precision")
            if isinstance(timestamp, int) and not isinstance(timestamp, bool) and precision in self.TIMESTAMP_PRECISION_FACTORS:
                # Preserve nanosecond timestamps through the Point API.
                point.time(timestamp * self.TIMESTAMP_PRECISION_FACTORS[precision], write_precision="ns")
            else:
                point.time(self.normalize_timestamp(timestamp, precision))
        return point

    def get_bucket(self, meta):
        """
        Resolve the target bucket for a write operation.
        """
        return meta.database or getattr(self, "database", None) or getattr(self, "bucket", None)

    def write_chunk(self, meta, chunk):
        """
        Write a formatted chunk using the InfluxDB write API.
        """
        bucket = self.get_bucket(meta)
        fields = chunk.get("fields", {})
        if not any(value is not None for value in fields.values()):
            log.warn("Storage skipped: chunk has no fields: {chunk}", chunk=chunk)
            return False
        point = self.format_point(chunk)
        self.write_api.write(bucket=bucket, record=point)
        self.databases_written_once.add(bucket)
        log.debug("Storage success: {chunk}", chunk=chunk)
        return True

    def query(self, expression: str, tdata: Munch = None):
        """
        Query InfluxDB using Flux and return records in the classic shape.
        """
        log.info("Database query: {expression}", expression=expression)
        query_csv = getattr(self.query_api, "query_csv", None)
        if callable(query_csv):
            rows = query_csv(expression, dialect=FLUX_QUERY_DIALECT)
            return self.convert_query_result([self.parse_query_csv(rows)])
        tables = self.query_api.query(expression)
        return self.convert_query_result(tables)

    @staticmethod
    def parse_query_csv(rows):
        """
        Parse annotated Flux CSV rows while preserving timestamp strings.

        The client's default Flux parser converts timestamps to ``datetime``,
        which truncates nanoseconds. Keeping the RFC3339Nano strings until
        DataFrame conversion preserves the original precision.
        """
        records = []
        columns = []
        data_types = []
        defaults = {}

        def parse_value(value, data_type):
            if value is None or value == "":
                return None
            if data_type == "string":
                return value
            if data_type == "boolean":
                return value == "true"
            if data_type in ("unsignedLong", "long"):
                return int(value)
            if data_type == "double":
                return float(value)
            if data_type == "base64Binary":
                return base64.b64decode(value)
            if data_type in ("dateTime:RFC3339", "dateTime:RFC3339Nano"):
                return value
            if data_type == "duration":
                return int(value)
            return value

        parsing_error = False
        for row in rows:
            if not row:
                continue
            if len(row) >= 3 and row[1] == "error" and row[2] == "reference":
                parsing_error = True
                continue
            if parsing_error:
                message = row[1] if len(row) > 1 else ""
                reference = row[2] if len(row) > 2 else ""
                raise FluxQueryException(message, reference)
            token = row[0]
            if token == "#datatype":
                data_types = row[1:]
                columns = []
                defaults = {}
                continue
            if token == "#group":
                continue
            if token == "#default":
                defaults = {index: row[index + 1] for index in range(len(row) - 1)}
                continue
            if not columns:
                columns = row[1:]
                continue
            record = OrderedDict()
            values = row[1:]
            for index, column in enumerate(columns):
                data_type = data_types[index] if index < len(data_types) else "string"
                value = values[index] if index < len(values) else ""
                if value == "":
                    value = defaults.get(index, "")
                record[column] = parse_value(value, data_type)
            records.append(record)
        return records

    @staticmethod
    def convert_query_result(tables):
        """
        Convert Flux tables into a list of dictionaries with a ``time`` key.
        """
        records = []
        for table in tables or []:
            table_records = getattr(table, "records", None)
            if table_records is None:
                table_records = table if isinstance(table, (list, tuple)) else [table]
            for record in table_records:
                values = getattr(record, "values", None)
                if values is None or callable(values):
                    values = dict(record) if hasattr(record, "keys") else {}
                item = OrderedDict()

                # Time first, to establish column ordering for data exports.
                time_value = values.get("time", values.get("_time"))
                if time_value is not None:
                    item["time"] = time_value

                # Support both pivoted records and default long-format Flux records.
                if "_field" in values:
                    item[values["_field"]] = values.get("_value")

                for key, value in values.items():
                    if key in (
                        "result", "table", "time", "_time", "_start", "_stop",
                        "_measurement", "_field", "_value",
                    ):
                        continue
                    item[key] = value
                records.append(item)
        return records

    @staticmethod
    def get_tags(data):
        """
        Derive tags from topology information.
        """
        return project(data, ["gateway", "node"])
