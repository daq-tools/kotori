# -*- coding: utf-8 -*-
# (c) 2020-2021 Andreas Motl <andreas@getkotori.org>
"""
# conftest.py: sharing fixture functions
https://docs.pytest.org/en/latest/fixture.html#conftest-py-sharing-fixture-functions
"""
import pytest
import logging

import pytest_twisted

from kotori import KotoriBootloader
from kotori.daq.model import TimeseriesDatabaseType
from test.util import boot_kotori, sleep
from test.settings.mqttkit import (
    cratedb_sensors, influx_sensors, influx_events, influxdb2_sensors, influxdb2_events,
    influxdb3_sensors, influxdb3_events, grafana, device_influx_sensors,
)

logger = logging.getLogger(__name__)

STARTUP_DELAY = 1.5

# Disable ellipsis truncation
# https://stackoverflow.com/questions/19171554/preventing-truncation-of-long-strings-in-pytest/60321834#60321834
#from _pytest.assertion import truncate
#truncate.DEFAULT_MAX_LINES = 9999
#truncate.DEFAULT_MAX_CHARS = 9999


@pytest.fixture(scope="session", autouse=True)
def mask_logs():

    # Tame logging of matplotlib, otherwise it would emit way too many log messages.
    logging.getLogger("matplotlib.font_manager").setLevel(logging.INFO)


def create_machinery(config, scope="package"):

    @pytest_twisted.inlineCallbacks
    @pytest.fixture(scope=scope)
    def machinery():

        # Invoke the machinery.
        logger.info('Spinning up machinery')

        #result = yield threads.deferToThread(boot_kotori)
        result = boot_kotori(config)
        assert isinstance(result, KotoriBootloader)

        logger.info(f"Delaying for {STARTUP_DELAY} seconds to wait for the machinery to start")
        waiter = sleep(STARTUP_DELAY)
        pytest_twisted.blockon(waiter)

        logger.info('Machinery is ready')
        yield result

    return machinery


machinery = create_machinery('./etc/test/main.ini')
machinery_cratedb = create_machinery('./etc/test/cratedb.ini')
machinery_influxdb2 = create_machinery('./etc/test/influxdb2.ini')
machinery_influxdb3 = create_machinery('./etc/test/influxdb3.ini')
reset_cratedb = cratedb_sensors.make_reset_measurement()
create_influxdb = influx_sensors.make_create_db()
reset_influxdb = influx_sensors.make_reset_measurement()
reset_grafana = grafana.make_reset(dbtype=TimeseriesDatabaseType.INFLUXDB1)
reset_grafana_cratedb = grafana.make_reset(dbtype=TimeseriesDatabaseType.CRATEDB)
reset_influxdb_events = influx_events.make_reset_measurement()
create_influxdb2 = influxdb2_sensors.make_create_db()
reset_influxdb2 = influxdb2_sensors.make_reset_measurement()
reset_influxdb2_events = influxdb2_events.make_reset_measurement()
create_influxdb3 = influxdb3_sensors.make_create_db()
reset_influxdb3 = influxdb3_sensors.make_reset_measurement()
reset_influxdb3_events = influxdb3_events.make_reset_measurement()

device_create_influxdb = device_influx_sensors.make_create_db()
device_reset_influxdb = device_influx_sensors.make_reset_measurement()

machinery_basic = create_machinery('./etc/test/basic.ini')


@pytest.fixture(scope="function")
def reset_grafana_influxdb2(machinery_influxdb2):
    grafana.reset([machinery_influxdb2], dbtype=TimeseriesDatabaseType.INFLUXDB2)


@pytest.fixture(scope="function")
def reset_grafana_influxdb3(machinery_influxdb3):
    grafana.reset([machinery_influxdb3], dbtype=TimeseriesDatabaseType.INFLUXDB3)
