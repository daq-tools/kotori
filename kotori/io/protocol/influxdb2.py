# -*- coding: utf-8 -*-
"""
Compatibility alias for the InfluxDB 2.x query transformer.
"""
from kotori.io.protocol.influx2 import (
    QueryTransformer,
    build_flux_annotation_query,
    build_flux_dashboard_query,
    build_flux_export_query,
    build_flux_filter,
    format_flux_stop_timestamp,
    format_flux_timestamp,
    quote_flux_string,
)

__all__ = [
    "QueryTransformer",
    "build_flux_annotation_query",
    "build_flux_dashboard_query",
    "build_flux_export_query",
    "build_flux_filter",
    "format_flux_stop_timestamp",
    "format_flux_timestamp",
    "quote_flux_string",
]
