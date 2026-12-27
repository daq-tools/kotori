# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
from twisted.logger import Logger

from kotori.io.protocol.util import compute_daterange
from kotori.util.common import quote_sql_identifier

log = Logger()


def quote_influx_identifier(value):
    """
    Quote an SQL identifier for InfluxDB 3.x, escaping embedded double quotes.
    """
    return '"' + str(value).replace('"', '""') + '"'


def quote_influx_literal(value):
    """
    Quote an SQL string literal for InfluxDB 3.x, escaping embedded single quotes.
    """
    return "'" + str(value).replace("'", "''") + "'"


def build_sql_dashboard_query(measurement, fieldname, tags=None):
    """
    Build an SQL query for an instant Grafana dashboard panel.
    """
    table = quote_influx_identifier(measurement)
    field = quote_influx_identifier(fieldname)
    predicates = ["$__timeFilter(time)"]
    for key, value in (tags or {}).items():
        predicates.append(f"{quote_influx_identifier(key)} = {quote_influx_literal(value)}")
    where = " AND ".join(predicates)
    return (
        f"SELECT $__dateBin(time) AS time, MEAN({field}) AS {field} "
        f"FROM {table} WHERE {where} "
        "GROUP BY $__dateBin(time) ORDER BY time"
    )


def build_sql_annotation_query(measurement):
    """
    Build an SQL query for Grafana annotations.
    """
    table = quote_influx_identifier(measurement)
    return f"SELECT time, title, text, tags FROM {table} WHERE $__timeFilter(time)"


class QueryTransformer:

    @classmethod
    def transform(cls, data):
        """
        Compute an InfluxDB 3.x SQL query expression from transformation data.
        Also compute date range from query parameters "from" and "to".
        """
        log.info("Querying database: {data}", data=data)

        from pyinfluxql import Query

        # TODO: Use ".date_range" API method
        time_begin, time_end = compute_daterange(data.get("from"), data.get("to"))

        # TODO: Add querying by tags.
        tags = {}

        table = quote_sql_identifier(data.measurement)
        # Use a placeholder so PyInfluxQL does not re-quote InfluxDB 3 identifiers.
        placeholder = "__influxdb3_table__"
        expression = str(Query('*').from_(placeholder).where(time__gte=time_begin, time__lte=time_end, **tags))
        expression = expression.replace(placeholder, table)

        return {
            'expression': expression,
            'time_begin': time_begin,
            'time_end': time_end,
        }
