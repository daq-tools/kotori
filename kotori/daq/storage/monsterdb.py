# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from copy import deepcopy
from uuid import uuid4

import requests
from funcy import project
from munch import Munch
from pyramid.settings import asbool
from twisted.logger import Logger

from influxdb.line_protocol import make_lines
from influxdb.resultset import ResultSet

from kotori.daq.storage.util import format_chunk

log = Logger()


class MonsterDBError(Exception):
    """
    Error returned by MonsterDB's HTTP API.
    """

    def __init__(self, message, status_code=None, code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class MonsterDBAdapter:
    """
    Kotori database backend adapter for MonsterDB.

    MonsterDB is a Rust database for time-series data, SQL, and JSON. It
    ingests sensor data via Influx Line Protocol and queries it using
    InfluxQL, SQL, or PromQL. Kotori uses its InfluxQL compatibility API for
    data acquisition and export.

    https://github.com/vogler75/monster-db
    """

    def __init__(self, settings=None, database=None):
        """
        Configure connectivity parameters and create the HTTP session.
        """
        settings = deepcopy(settings) or {}
        settings.setdefault("host", "localhost")
        settings.setdefault("port", "8086")
        settings.setdefault("admin_port", "8089")
        settings.setdefault("scheme", "http")
        settings.setdefault("database", database)
        settings.setdefault("username", None)
        settings.setdefault("password", None)
        settings.setdefault("token", None)
        settings.setdefault("timeout", 10)
        settings.setdefault("pool_size", 10)
        settings.setdefault("auto_create_database", True)

        settings["port"] = int(settings["port"])
        if settings.get("admin_port") not in (None, ""):
            settings["admin_port"] = int(settings["admin_port"])
        settings["timeout"] = float(settings["timeout"])
        settings["pool_size"] = int(settings["pool_size"])
        settings["auto_create_database"] = asbool(settings["auto_create_database"])

        self.__dict__.update(**settings)

        self.host_uri = "{scheme}://{host}:{port}".format(**self.__dict__)
        self.admin_uri = None
        if self.admin_port:
            self.admin_uri = "{scheme}://{host}:{admin_port}".format(**self.__dict__)

        self.headers = {"Accept": "application/json"}
        if self.token:
            self.headers["Authorization"] = "Bearer {}".format(self.token)
        self.auth = None
        if self.username and not self.token:
            self.auth = (self.username, self.password or "")

        self.session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=self.pool_size,
            pool_maxsize=self.pool_size,
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # Bookkeeping for all databases having been touched already.
        self.databases_written_once = set()

        log.info("Storage target is {uri}", uri=self.host_uri)

    def request(self, method, url, **kwargs):
        """
        Perform an HTTP request and translate error responses to MonsterDBError.
        """
        headers = dict(self.headers)
        headers.update(kwargs.pop("headers", {}))
        if self.auth and "Authorization" not in headers:
            kwargs.setdefault("auth", self.auth)
        response = self.session.request(method, url, headers=headers, timeout=self.timeout, **kwargs)
        if response.status_code >= 400:
            code = None
            message = response.text
            try:
                payload = response.json()
                if isinstance(payload, dict):
                    message = payload.get("error", payload.get("message", message))
                    code = payload.get("code")
            except ValueError:
                pass
            raise MonsterDBError(
                message or "MonsterDB request failed with HTTP {}".format(response.status_code),
                status_code=response.status_code,
                code=code,
            )
        return response

    def url(self, path):
        return "{}{}".format(self.host_uri, path)

    def admin_url(self, path):
        if not self.admin_uri:
            raise MonsterDBError("MonsterDB admin_port is not configured")
        return "{}{}".format(self.admin_uri, path)

    def close(self):
        """
        Close the underlying HTTP session.
        """
        self.session.close()

    @staticmethod
    def is_unknown_database_error(ex):
        """
        Check whether a MonsterDB error indicates an unknown database.
        """
        if getattr(ex, "code", None) == "3D000":
            return True
        return "unknown database" in str(ex).lower()

    def create_database(self, database):
        """
        Create a database through MonsterDB's GraphQL management API.
        """
        log.info('Creating MonsterDB database "{database}"', database=database)
        query = """
mutation CreateDatabase($input: CreateDatabase!) {
  createDatabase(input: $input) {
    state
    requestId
    resourceId
    revision
    commitIndex
    issues { code path message }
  }
}
""".strip()
        variables = {
            "input": {
                "requestId": "kotori-create-database-{}".format(uuid4()),
                "name": database,
            }
        }
        response = self.request(
            "POST",
            self.admin_url("/graphql"),
            json={"query": query, "variables": variables},
        )
        payload = response.json()
        if payload.get("errors"):
            message = "; ".join(str(item.get("message", item)) for item in payload["errors"])
            raise MonsterDBError(message)

        receipt = (payload.get("data") or {}).get("createDatabase") or {}
        issues = receipt.get("issues") or []
        if receipt.get("state") == "APPLIED":
            return
        if any(issue.get("code") == "42P04" for issue in issues):
            return
        code = issues[0].get("code") if issues else None
        message = "; ".join(issue.get("message", "") for issue in issues)
        if "already exists" in message.lower():
            return
        raise MonsterDBError(
            message or "Unable to create MonsterDB database: state={}".format(receipt.get("state")),
            code=code,
        )

    def query(self, expression: str, tdata: Munch = None):
        """
        Query MonsterDB using InfluxQL and return results in ResultSet form.
        """
        log.info(f"Database query: {expression}")
        database = getattr(tdata, "database", None) if tdata else None
        database = database or self.database
        params = {"q": expression}
        if database:
            params["db"] = database
        try:
            response = self.request("GET", self.url("/query"), params=params)
        except MonsterDBError as ex:
            if self.is_unknown_database_error(ex):
                return []
            raise
        payload = response.json()
        if "error" in payload:
            raise MonsterDBError(payload["error"], code=payload.get("code"))
        results = payload.get("results") or []
        if not results:
            return []
        result_sets = []
        for result in results:
            if "error" in result:
                raise MonsterDBError(result["error"], code=result.get("code"))
            result_sets.append(ResultSet(result))
        if len(result_sets) == 1:
            return result_sets[0]
        return result_sets

    def write(self, meta, data):
        """
        Write one reading or a bulk list of readings to MonsterDB.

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
        Format ingress data chunk and store it into MonsterDB.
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
                "Problem connecting to MonsterDB at {uri}: {ex}", uri=self.host_uri, ex=ex
            )
            raise
        except MonsterDBError as ex:
            if self.is_unknown_database_error(ex) and self.auto_create_database:
                self.create_database(meta.database)
                return self.write_chunk(meta, chunk)
            raise

    def write_chunk(self, meta, chunk):
        """
        Write a formatted chunk using Influx Line Protocol.
        """
        database = meta.database or self.database
        precision = chunk.get("time_precision")
        payload = make_lines({"points": [chunk]}, precision=precision)
        response = self.request(
            "POST",
            self.url("/write"),
            params={"db": database, "precision": precision},
            data=payload.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
        )
        success = response.status_code == 204
        if success:
            self.databases_written_once.add(database)
            log.debug("Storage success: {chunk}", chunk=chunk)
        else:
            log.error("Storage failed: {chunk}", chunk=chunk)
        return success

    @staticmethod
    def get_tags(data):
        return project(data, ["gateway", "node"])
