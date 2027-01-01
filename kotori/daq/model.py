# -*- coding: utf-8 -*-
# (c) 2023 Andreas Motl, <andreas@getkotori.org>
import re
from enum import Enum


class TimeseriesDatabaseType(Enum):
    CRATEDB = "cratedb"
    INFLUXDB1 = "influxdb"
    INFLUXDB2 = "influxdb2"


def is_influxdb2_settings(settings):
    """
    Determine whether an ``[influxdb]`` configuration selects InfluxDB 2.x.
    """
    if not settings:
        return False
    for key in ("version", "api_version"):
        if key in settings and re.match(r"^v?2(?:\.\d+)*(?:\.x)?$", str(settings[key]).strip(), re.IGNORECASE):
            return True
    return False


def get_influxdb_settings(settings, dbtype=None):
    """
    Return the configuration section for the selected InfluxDB backend.
    """
    settings = settings or {}
    dbtype = dbtype or get_database_type(settings)
    if dbtype is TimeseriesDatabaseType.INFLUXDB2:
        if "influxdb2" in settings:
            return settings["influxdb2"]
        return settings.get("influxdb")
    if dbtype is TimeseriesDatabaseType.INFLUXDB1:
        return settings.get("influxdb")
    return None


def get_database_type(settings, scheme=None):
    """
    Determine the time series database type from settings and optional target scheme.
    """
    settings = settings or {}
    types = {
        "influxdb": TimeseriesDatabaseType.INFLUXDB1,
        "influxdb2": TimeseriesDatabaseType.INFLUXDB2,
        "cratedb": TimeseriesDatabaseType.CRATEDB,
    }
    if scheme in types:
        if scheme == "influxdb":
            if "influxdb" not in settings:
                return None
            if is_influxdb2_settings(settings["influxdb"]):
                return TimeseriesDatabaseType.INFLUXDB2
            return TimeseriesDatabaseType.INFLUXDB1
        if scheme == "influxdb2":
            if "influxdb2" in settings:
                return TimeseriesDatabaseType.INFLUXDB2
            if "influxdb" in settings and is_influxdb2_settings(settings["influxdb"]):
                return TimeseriesDatabaseType.INFLUXDB2
            return None
        if scheme not in settings:
            return None
        return types[scheme]
    if "influxdb2" in settings:
        return TimeseriesDatabaseType.INFLUXDB2
    if "influxdb" in settings:
        if is_influxdb2_settings(settings["influxdb"]):
            return TimeseriesDatabaseType.INFLUXDB2
        return TimeseriesDatabaseType.INFLUXDB1
    if "cratedb" in settings:
        return TimeseriesDatabaseType.CRATEDB
    return None
