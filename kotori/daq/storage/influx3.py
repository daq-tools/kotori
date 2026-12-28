# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import re
from collections import OrderedDict
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal

import requests
from funcy import project
from influxdb_client import Point
from munch import Munch
from twisted.logger import Logger

from kotori.daq.storage.util import format_chunk

log = Logger()


class InfluxDB3Adapter:
    """
    Kotori database backend adapter for InfluxDB 3.x.

    InfluxDB 3.x stores time series data in databases and tables, accepts line
    protocol writes through the v3 HTTP API, and queries data with SQL or InfluxQL.
    Kotori's ``database`` storage location maps to an InfluxDB database, and the
    ``measurement`` maps to a table.
    """

    def __init__(self, settings=None, database=None):
        """
        Configure connectivity parameters and prepare the HTTP session.
        """
        settings = deepcopy(settings) or {}

        settings.setdefault("host", "localhost")
        settings.setdefault("port", "8181")
        settings["port"] = int(settings["port"])

        if not settings.get("url"):
            scheme = settings.get("scheme", "http")
            settings["url"] = f"{scheme}://{settings['host']}:{settings['port']}"
        settings["url"] = settings["url"].rstrip("/")

        settings.setdefault("token", "")
        settings.setdefault("database", database)
        settings.setdefault("timeout", 10)

        settings["token"] = str(settings["token"] or "").strip()
        settings["timeout"] = int(float(settings["timeout"]))

        self.__dict__.update(**settings)

        # Bookkeeping for all databases having been touched already.
        self.databases_written_once = set()

        self.host_uri = self.url

        log.info("Storage target is {uri}", uri=self.host_uri)

        self.session = requests.Session()
        if self.token:
            self.session.headers["Authorization"] = f"Bearer {self.token}"

    def write(self, meta, data):
        """
        Write one reading or a bulk list of readings to InfluxDB 3.x.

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
            if self.is_database_not_found_error(ex):
                log.info('Creating database "{database}"', database=meta.database)
                self.create_database(meta.database)
                # Attempt second write.
                return self.write_chunk(meta, chunk)
            raise

    @staticmethod
    def is_database_not_found_error(ex):
        """
        Check whether an exception indicates an unknown database.
        """
        response = getattr(ex, "response", None)
        if response is None:
            return False
        if getattr(response, "status_code", None) == 404:
            return True
        message = str(getattr(response, "text", "") or "").lower()
        return "database" in message and "not found" in message

    def create_database(self, database_name):
        """
        Create a database through the InfluxDB 3 configuration API.
        """
        response = self.session.post(
            f"{self.url}/api/v3/configure/database",
            json={"db": database_name},
            timeout=self.timeout,
        )
        if response.status_code in (200, 201, 409):
            return
        response.raise_for_status()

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
        Convert a Kotori data chunk into an InfluxDB line protocol ``Point``.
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

    def write_chunk(self, meta, chunk):
        """
        Write a formatted chunk using the InfluxDB 3 v3 line protocol API.
        """
        database = meta.database or getattr(self, "database", None)
        line = self.format_point(chunk).to_line_protocol()
        response = self.session.post(
            f"{self.url}/api/v3/write_lp",
            params={"db": database, "precision": "ns"},
            data=line.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            timeout=self.timeout,
        )
        if not 200 <= response.status_code < 300:
            log.error(
                "Storage failed: status={status}, response={text}, chunk={chunk}",
                status=response.status_code,
                text=getattr(response, "text", ""),
                chunk=chunk,
            )
            response.raise_for_status()
        self.databases_written_once.add(database)
        log.debug("Storage success: {chunk}", chunk=chunk)
        return True

    def query(self, expression: str, tdata: Munch = None):
        """
        Query InfluxDB 3.x with SQL and return records in the classic shape.
        """
        log.info("Database query: {expression}", expression=expression)
        database = None
        if tdata is not None:
            database = tdata.get("database") if hasattr(tdata, "get") else None
        database = database or getattr(self, "database", None)

        response = self.session.get(
            f"{self.url}/api/v3/query_sql",
            params={"db": database, "q": expression, "format": "json"},
            timeout=self.timeout,
        )
        if self.is_missing_resource_response(response):
            return []
        if not 200 <= response.status_code < 300:
            response.raise_for_status()
        return self.convert_query_result(response.json())

    @staticmethod
    def is_missing_resource_response(response):
        """
        Return whether a query response indicates a missing database or table.
        """
        status = getattr(response, "status_code", None)
        if status == 404:
            return True
        if status == 400:
            message = str(getattr(response, "text", "") or "").lower()
            return "not found" in message
        return False

    @staticmethod
    def normalize_query_time(value):
        """
        Normalize InfluxDB query timestamps to UTC strings with a timezone suffix.
        """
        if value is None:
            return None
        if isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if isinstance(value, str):
            text = value.strip()
            if text.endswith("Z") or re.search(r"[+-]\d\d:\d\d$", text):
                return text
            return text + "Z"
        return value

    @staticmethod
    def convert_query_result(rows):
        """
        Convert SQL query rows into a list of dictionaries with a ``time`` key.
        """
        records = []
        for row in rows or []:
            item = OrderedDict()
            if "time" in row:
                item["time"] = InfluxDB3Adapter.normalize_query_time(row["time"])
            for key, value in row.items():
                if key == "time":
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
