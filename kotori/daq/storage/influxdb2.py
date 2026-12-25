# -*- coding: utf-8 -*-
"""
Compatibility alias for the InfluxDB 2.x storage adapter.
"""
from kotori.daq.storage.influx2 import InfluxDB2Adapter

InfluxDBV2Adapter = InfluxDB2Adapter

__all__ = ["InfluxDB2Adapter", "InfluxDBV2Adapter"]
