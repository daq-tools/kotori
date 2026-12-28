# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from datetime import datetime, timezone

import arrow
from twisted.logger import Logger

from kotori.io.protocol.util import compute_daterange

log = Logger()


def quote_flux_string(value):
    """
    Quote a string literal safely for use in a Flux expression.
    """
    escapes = {
        "\\": "\\\\",
        '"': '\\"',
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }
    chars = []
    for char in str(value):
        if char in escapes:
            chars.append(escapes[char])
        elif ord(char) < 0x20 or ord(char) == 0x7f:
            chars.append(f"\\x{ord(char):02x}")
        else:
            chars.append(char)
    escaped = "".join(chars).replace("${", "\\${")
    return f'"{escaped}"'


def format_flux_stop_timestamp(value):
    """
    Format an inclusive endpoint as an exclusive Flux stop timestamp.
    """
    timestamp = format_flux_timestamp(value)
    body = timestamp[:-1]
    if "." in body:
        whole, fraction = body.split(".", 1)
        nanoseconds = int(fraction.ljust(9, "0"))
    else:
        whole, nanoseconds = body, 0
    nanoseconds += 1
    if nanoseconds >= 1_000_000_000:
        incremented = arrow.get(whole).shift(seconds=1)
        whole = incremented.datetime.replace(tzinfo=None).isoformat()
        nanoseconds = 0
    if nanoseconds:
        fraction = f"{nanoseconds:09d}".rstrip("0")
        return f"{whole}.{fraction}Z"
    return f"{whole}Z"


def format_flux_timestamp(value):
    """
    Format a datetime, Arrow object, or timestamp string as UTC RFC3339.
    """
    if isinstance(value, str):
        timestamp = arrow.get(value)
    elif isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        timestamp = arrow.get(value)
    elif hasattr(value, "datetime"):
        timestamp = arrow.get(value.datetime)
    else:
        timestamp = arrow.get(value)
    timestamp = timestamp.to("utc")
    return timestamp.datetime.replace(tzinfo=None).isoformat() + "Z"


def build_flux_filter(measurement=None, fieldname=None, tags=None):
    """
    Build a Flux predicate for measurement, field, and optional tag filters.
    """
    predicates = []
    if measurement is not None:
        predicates.append(f"r._measurement == {quote_flux_string(measurement)}")
    if fieldname is not None:
        predicates.append(f"r._field == {quote_flux_string(fieldname)}")
    for key, value in (tags or {}).items():
        predicates.append(f"r[{quote_flux_string(key)}] == {quote_flux_string(value)}")
    if not predicates:
        return "true"
    return " and ".join(predicates)


def build_flux_export_query(bucket, measurement, time_begin, time_end, tags=None):
    """
    Build a Flux query for exporting readings of a measurement into wide rows.
    """
    predicate = build_flux_filter(measurement=measurement, tags=tags)
    return "\n".join([
        f"from(bucket: {quote_flux_string(bucket)})",
        f"  |> range(start: {format_flux_timestamp(time_begin)}, stop: {format_flux_stop_timestamp(time_end)})",
        f"  |> filter(fn: (r) => {predicate})",
        '  |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")',
    ])


def build_flux_dashboard_query(bucket, measurement, fieldname, tags=None):
    """
    Build a Flux query for an instant Grafana dashboard panel.
    """
    predicate = build_flux_filter(measurement=measurement, fieldname=fieldname, tags=tags)
    return "\n".join([
        f"from(bucket: {quote_flux_string(bucket)})",
        "  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)",
        f"  |> filter(fn: (r) => {predicate})",
        "  |> aggregateWindow(every: v.windowPeriod, fn: mean, createEmpty: false)",
    ])


def build_flux_annotation_query(bucket, measurement, tags=None):
    """
    Build a Flux query for Grafana annotations using event fields.
    """
    predicate = build_flux_filter(measurement=measurement, tags=tags)
    return "\n".join([
        f"from(bucket: {quote_flux_string(bucket)})",
        "  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)",
        f"  |> filter(fn: (r) => {predicate})",
        '  |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")',
    ])


class QueryTransformer:

    @classmethod
    def transform(cls, data):
        """
        Compute an InfluxDB 2.x Flux query expression from transformation data.
        Also compute date range from query parameters "from" and "to".
        """
        log.info("Querying database: {data}", data=data)

        time_begin, time_end = compute_daterange(data.get("from"), data.get("to"))
        tags = {}

        expression = build_flux_export_query(
            bucket=data.database,
            measurement=data.measurement,
            time_begin=time_begin,
            time_end=time_end,
            tags=tags,
        )

        return {
            "expression": expression,
            "time_begin": time_begin,
            "time_end": time_end,
        }
