# -*- coding: utf-8 -*-
# (c) 2023 Andreas Motl, <andreas@getkotori.org>
import re
from enum import Enum


class TimeseriesDatabaseType(Enum):
    CRATEDB = "cratedb"
    INFLUXDB1 = "influxdb"
    INFLUXDB2 = "influxdb2"
    INFLUXDB3 = "influxdb3"


def get_influxdb_version(settings):
    """
    Determine the configured InfluxDB major version from an ``[influxdb]`` section.
    """
    if not settings:
        return None
    for key in ("version", "api_version"):
        if key in settings:
            value = str(settings[key]).strip()
            if re.match(r"^v?2(?:\.\d+)*(?:\.x)?$", value, re.IGNORECASE):
                return 2
            if re.match(r"^v?3(?:\.\d+)*(?:\.x)?$", value, re.IGNORECASE):
                return 3
    return None


def is_influxdb2_settings(settings):
    """
    Determine whether an ``[influxdb]`` configuration selects InfluxDB 2.x.
    """
    return get_influxdb_version(settings) == 2


def is_influxdb3_settings(settings):
    """
    Determine whether an ``[influxdb]`` configuration selects InfluxDB 3.x.
    """
    return get_influxdb_version(settings) == 3


def get_influxdb_settings(settings, dbtype=None):
    """
    Return the configuration section for the selected InfluxDB backend.
    """
    settings = settings or {}
    dbtype = dbtype or get_database_type(settings)
    if dbtype is TimeseriesDatabaseType.INFLUXDB3:
        if "influxdb3" in settings:
            return settings["influxdb3"]
        return settings.get("influxdb")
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
        "influxdb3": TimeseriesDatabaseType.INFLUXDB3,
        "cratedb": TimeseriesDatabaseType.CRATEDB,
    }
    if scheme in types:
        if scheme == "influxdb":
            if "influxdb" not in settings:
                return None
            version = get_influxdb_version(settings["influxdb"])
            if version == 3:
                return TimeseriesDatabaseType.INFLUXDB3
            if version == 2:
                return TimeseriesDatabaseType.INFLUXDB2
            return TimeseriesDatabaseType.INFLUXDB1
        if scheme == "influxdb2":
            if "influxdb2" in settings:
                return TimeseriesDatabaseType.INFLUXDB2
            if "influxdb" in settings and is_influxdb2_settings(settings["influxdb"]):
                return TimeseriesDatabaseType.INFLUXDB2
            return None
        if scheme == "influxdb3":
            if "influxdb3" in settings:
                return TimeseriesDatabaseType.INFLUXDB3
            if "influxdb" in settings and is_influxdb3_settings(settings["influxdb"]):
                return TimeseriesDatabaseType.INFLUXDB3
            return None
        if scheme not in settings:
            return None
        return types[scheme]
    if "influxdb3" in settings:
        return TimeseriesDatabaseType.INFLUXDB3
    if "influxdb2" in settings:
        return TimeseriesDatabaseType.INFLUXDB2
    if "influxdb" in settings:
        version = get_influxdb_version(settings["influxdb"])
        if version == 3:
            return TimeseriesDatabaseType.INFLUXDB3
        if version == 2:
            return TimeseriesDatabaseType.INFLUXDB2
        return TimeseriesDatabaseType.INFLUXDB1
    if "cratedb" in settings:
        return TimeseriesDatabaseType.CRATEDB
    return None
