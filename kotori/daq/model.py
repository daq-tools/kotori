# -*- coding: utf-8 -*-
# (c) 2023 Andreas Motl, <andreas@getkotori.org>
from enum import Enum


class TimeseriesDatabaseType(Enum):
    CRATEDB = "cratedb"
    INFLUXDB1 = "influxdb"


def get_database_type(settings, scheme=None):
    """
    Determine the time series database type from settings and optional target scheme.
    """
    settings = settings or {}
    types = {
        "influxdb": TimeseriesDatabaseType.INFLUXDB1,
        "cratedb": TimeseriesDatabaseType.CRATEDB,
    }
    if scheme in types:
        if scheme not in settings:
            return None
        return types[scheme]
    if "influxdb" in settings:
        return TimeseriesDatabaseType.INFLUXDB1
    if "cratedb" in settings:
        return TimeseriesDatabaseType.CRATEDB
    return None
