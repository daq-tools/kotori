# -*- coding: utf-8 -*-
"""
Compatibility alias for the InfluxDB 3.x storage adapter.
"""
from kotori.daq.storage.influx3 import InfluxDB3Adapter

InfluxDBV3Adapter = InfluxDB3Adapter

__all__ = ["InfluxDB3Adapter", "InfluxDBV3Adapter"]
