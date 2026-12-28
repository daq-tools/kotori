# -*- coding: utf-8 -*-
# (c) 2020-2021 Andreas Motl <andreas@getkotori.org>
import logging
import os
import re

import pytest
import pytest_twisted
from twisted.internet import threads

from test.settings.mqttkit import (
    settings, cratedb_sensors, influx_sensors, influxdb2_sensors, influxdb3_sensors,
    PROCESS_DELAY_MQTT, device_influx_sensors,
)
from test.util import mqtt_json_sensor, mqtt_ndjson_sensor, sleep, mqtt_sensor

logger = logging.getLogger(__name__)


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
def test_mqtt_to_influxdb_json_single(machinery, create_influxdb, reset_influxdb):
    """
    Publish single reading in JSON format to MQTT broker
    and proof it is stored in the InfluxDB database.

    Addressing: Classic WAN path
    Example:    mqttkit-1/network/gateway/node
    Database:   InfluxDB
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt_topic_json, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.cratedb
def test_mqtt_to_cratedb_json_single(monkeypatch, machinery_cratedb, reset_cratedb):
    """
    Publish single reading in JSON format to MQTT broker
    and proof it is stored in the CrateDB database.

    Addressing: Classic WAN path
    Example:    mqttkit-1/network/gateway/node
    Database:   CrateDB
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt2_topic_json, data)

    # Wait for the asynchronous processing to store the reading.
    record = yield cratedb_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.influxdb2
def test_mqtt_to_influxdb2_json_single(machinery_influxdb2, create_influxdb2, reset_influxdb2):
    """
    Publish single reading in JSON format to MQTT broker
    and proof it is stored in the InfluxDB 2.x bucket.

    Addressing: Classic WAN path
    Example:    mqttkit-3/network/gateway/node
    Database:   InfluxDB 2.x
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt3_topic_json, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influxdb2_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.influxdb3
def test_mqtt_to_influxdb3_json_single(machinery_influxdb3, create_influxdb3, reset_influxdb3):
    """
    Publish single reading in JSON format to MQTT broker
    and proof it is stored in the InfluxDB 3.x database.

    Addressing: Classic WAN path
    Example:    mqttkit-4/network/gateway/node
    Database:   InfluxDB 3.x
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt4_topic_json, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influxdb3_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
def test_mqtt_to_influxdb_json_bulk(machinery, create_influxdb, reset_influxdb):
    """
    Publish multiple readings in JSON format to MQTT broker
    and proof it is stored in the InfluxDB database.
    """

    # Submit multiple measurements, without timestamp.
    data = [
        {
            'temperature': 21.42,
            'humidity': 41.55,
        },
        {
            'temperature': 42.84,
            'humidity': 83.1,
        },
    ]
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt_topic_json, data)

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB.
    records = yield influx_sensors.wait_for_record_count(2)
    for record in records:
        del record['time']

    # InfluxDB does not guarantee result order without explicit timestamps.
    records.sort(key=lambda record: record['temperature'])
    assert records == [
        {u'temperature': 21.42, u'humidity': 41.55},
        {u'temperature': 42.84, u'humidity': 83.1},
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
def test_mqtt_to_influxdb_json_compact_bulk(machinery, create_influxdb, reset_influxdb):
    """
    Publish multiple readings in compact JSON format to MQTT broker
    and proof they are stored in the InfluxDB database.
    """

    # Submit multiple measurements, with timestamps as keys.
    data = {
        "1611082554": {
            "temperature": 21.42,
            "humidity": 41.55,
        },
        "1611082568": {
            "temperature": 42.84,
            "humidity": 83.1,
        },
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt_topic_json_compact, data)

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB with the timestamps from the payload.
    records = yield influx_sensors.wait_for_record_count(2)
    records.sort(key=lambda record: record['time'])
    assert records == [
        {'time': '2021-01-19T18:55:54Z', 'temperature': 21.42, 'humidity': 41.55},
        {'time': '2021-01-19T18:56:08Z', 'temperature': 42.84, 'humidity': 83.1},
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
def test_mqtt_to_influxdb_ndjson_bulk(machinery, create_influxdb, reset_influxdb):
    """
    Publish multiple readings in NDJSON format to MQTT broker
    and proof they are stored in the InfluxDB database.
    """

    # Submit multiple measurements, without timestamp.
    data = [
        {
            'temperature': 21.42,
            'humidity': 41.55,
        },
        {
            'temperature': 42.84,
            'humidity': 83.1,
        },
    ]
    yield threads.deferToThread(mqtt_ndjson_sensor, settings.mqtt_topic_ndjson, data)

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB.
    records = yield influx_sensors.wait_for_record_count(2)
    for record in records:
        del record['time']

    records.sort(key=lambda record: record['temperature'])
    assert records == [
        {u'temperature': 21.42, u'humidity': 41.55},
        {u'temperature': 42.84, u'humidity': 83.1},
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.legacy
def test_mqtt_to_influxdb_json_legacy_topic(machinery, create_influxdb, reset_influxdb):
    """
    Publish single reading in JSON format to MQTT broker on legacy suffix
    and proof it is stored in the InfluxDB database.

    Addressing: Classic WAN path
    Example:    mqttkit-1/network/gateway/node
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.mqtt_topic_json_legacy, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    assert 'temperature' in record or 'humidity' in record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
def test_mqtt_to_influxdb_discrete(machinery, create_influxdb, reset_influxdb):
    """
    Publish discrete values to the MQTT broker
    and proof they are stored in the InfluxDB database.

    Addressing: Classic WAN path + discrete
    Example:    mqttkit-1/network/gateway/node/data/field
    """

    # Submit discrete measurement values, without timestamp.
    topic_temperature = settings.mqtt_topic_single + '/temperature'
    topic_humidity = settings.mqtt_topic_single + '/humidity'
    yield threads.deferToThread(mqtt_sensor, topic_temperature, 42.84)
    yield threads.deferToThread(mqtt_sensor, topic_humidity, 83.1)

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB.
    records = yield influx_sensors.wait_for_record_count(2, require_complete=False)
    record = records[0]
    assert 'temperature' in record or 'humidity' in record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.device
def test_mqtt_to_influxdb_json_wan_device(machinery, device_create_influxdb, device_reset_influxdb):
    """
    Run MQTT data acquisition with per-device addressing.

    Addressing: SensorWAN direct-device
    Example:    mqttkit-1/device/123e4567-e89b-12d3-a456-426614174000
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.direct_mqtt_topic_device, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield device_influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.device
def test_mqtt_to_influxdb_json_wan_channel_success(machinery, create_influxdb, reset_influxdb):
    """
    Run MQTT data acquisition with per-device dashed-topo addressing.

    Addressing: Per-device WAN, with dashed topology decoding
    Example:    mqttkit-1/channel/network-gateway-node
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.direct_mqtt_topic_channel, data)

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.device
def test_mqtt_to_influxdb_json_wan_channel_access_denied(machinery, create_influxdb, reset_influxdb):
    """
    Run MQTT data acquisition with per-device dashed-topo addressing.

    Addressing: Per-device WAN, with dashed topology decoding
    Example:    mqttkit-1/channel/network-gateway-node
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield threads.deferToThread(mqtt_json_sensor, settings.direct_mqtt_topic_channel_denied, data)

    # Wait for some time to process the message.
    yield sleep(PROCESS_DELAY_MQTT)

    # Proof that no data arrived in InfluxDB.
    with pytest.raises(AssertionError) as ex:
        influx_sensors.get_first_record()
    assert ex.match(re.escape("No data in database: len(result) = 0"))

    # FIXME: How to find `"Rejected access to SensorWAN network: another"` within log output?
