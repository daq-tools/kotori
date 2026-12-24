# -*- coding: utf-8 -*-
# (c) 2020-2021 Andreas Motl <andreas@getkotori.org>
import json
import logging

import pytest
import pytest_twisted
import requests
from twisted.internet import threads

from test.settings.mqttkit import settings, influx_sensors, device_influx_sensors
from test.util import http_json_sensor, http_ndjson_sensor, http_form_sensor, http_csv_sensor, http_raw

logger = logging.getLogger(__name__)


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_json_valid(machinery, create_influxdb, reset_influxdb):
    """
    Submit single reading in JSON format to HTTP API
    and proof it is stored in the InfluxDB database.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(http_json_sensor, settings.channel_path_data, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([{"type": "info", "message": "Received #1 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'temperature': 25.26, u'humidity': 51.8}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_json_compact_bulk(machinery, create_influxdb, reset_influxdb):
    """
    Submit multiple readings in compact JSON format to HTTP API
    and proof they are stored in the InfluxDB database.
    """

    # Submit multiple measurements, with timestamps as keys.
    data = {
        "1611082554": {
            "temperature": 21.42,
            "humidity": 41.55,
            "PASSKEY": "secret",
        },
        "1611082568": {
            "temperature": 42.84,
            "humidity": 83.1,
        },
    }
    deferred = threads.deferToThread(http_json_sensor, settings.channel_path_data_compact, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.headers['Channel-Id'] == '/mqttkit-1/itest/foo/bar'
    assert response.content == json.dumps([{"type": "info", "message": "Received #2 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB with the timestamps from the payload.
    records = yield influx_sensors.wait_for_record_count(2)
    records.sort(key=lambda record: record['time'])
    assert records == [
        {'time': '2021-01-19T18:55:54Z', 'temperature': 21.42, 'humidity': 41.55},
        {'time': '2021-01-19T18:56:08Z', 'temperature': 42.84, 'humidity': 83.1},
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_ndjson_bulk(machinery, create_influxdb, reset_influxdb):
    """
    Submit multiple readings in NDJSON format to HTTP API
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
    deferred = threads.deferToThread(http_ndjson_sensor, settings.channel_path_data_ndjson, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.headers['Channel-Id'] == '/mqttkit-1/itest/foo/bar'
    assert response.content == json.dumps([{"type": "info", "message": "Received #2 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB.
    records = yield influx_sensors.wait_for_record_count(2)
    for record in records:
        del record['time']

    records.sort(key=lambda record: record['temperature'])
    assert records == [
        {'temperature': 21.42, 'humidity': 41.55},
        {'temperature': 42.84, 'humidity': 83.1},
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.device
def test_http_json_wan_device(machinery, device_create_influxdb, device_reset_influxdb):
    """
    Run HTTP data acquisition with per-device addressing.

    Addressing: SensorWAN direct-device
    Example:    mqttkit-1/device/123e4567-e89b-12d3-a456-426614174000
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(http_json_sensor, settings.direct_http_path_device, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([{"type": "info", "message": "Received #1 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield device_influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'temperature': 25.26, u'humidity': 51.8}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.device
def test_http_json_wan_channel(machinery, create_influxdb, reset_influxdb):
    """
    Run MQTT data acquisition with per-device dashed-topo addressing.

    Addressing: SensorWAN direct-channel, with dashed topology decoding
    Example:    mqttkit-1/channel/network-gateway-node
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(http_json_sensor, settings.direct_http_path_channel, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([{"type": "info", "message": "Received #1 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'temperature': 25.26, u'humidity': 51.8}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_json_invalid(machinery):
    """
    Submit invalid JSON payload as HTTP request to HTTP API and check for appropriate error response.
    """

    # Submit empty request.
    deferred = threads.deferToThread(http_raw, settings.channel_path_data, headers={"Content-Type": "application/json"}, data='foobar')
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 400
    assert response.content == b'Unhandled exception: Expecting value: line 1 column 1 (char 0)'


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_urlencoded(machinery, create_influxdb, reset_influxdb):
    """
    Submit single reading in ``x-www-form-urlencoded`` format to HTTP API
    and proof it is stored in the InfluxDB database.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(http_form_sensor, settings.channel_path_data, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([{"type": "info", "message": "Received #1 readings"}], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'temperature': 25.26, u'humidity': 51.8}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.mongodb
def test_http_csv_comma_valid(machinery, create_influxdb, reset_influxdb):
    """
    Submit single reading in CSV format to HTTP API
    and proof it is stored in the InfluxDB database.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(http_csv_sensor, settings.channel_path_data, data)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([
        {"type": "info", "message": "Received header fields ['temperature', 'humidity']"},
        {"type": "info", "message": "Received #1 readings"},
    ], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store the reading.
    # Proof that data arrived in InfluxDB.
    record = yield influx_sensors.wait_for_record()
    del record['time']
    assert record == {u'temperature': 25.26, u'humidity': 51.8}
    yield record


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.mongodb
def test_http_csv_semicolon_valid(machinery, create_influxdb, reset_influxdb):
    """
    Submit two readings in Variometer CSV format to HTTP API
    and proof they are stored in the InfluxDB database.
    """

    # Submit a single measurement, with timestamp.
    def submit():
        data = """
            Runtime;BatVolt;batPercent;Date;Time;Startflag;alt[ft];Pressure[hpa];SensorTemp[Deg];QNH[hpa];VAR[m/s];Envelope Temp[Deg];HDG[deg];GS[kt];GPS_Alt[m];Lat[deg];Lon[deg];
            05;4.0;75.67;21/09/21;07:21:55;0;2213.7;934.79;17.03;1013.25; +0.0;0.00;  0;0.0;  0;0.000000;0.000000;
            06;4.0;75.23;21/09/21;07:21:56;0;2213.5;934.80;17.15;1013.25; +0.0;0.00;  0;0.0;  0;0.000000;0.000000;
        """.strip()
        uri = 'http://localhost:24642/api{}'.format(settings.channel_path_data)
        return requests.post(uri, data=data, headers={'Content-Type': 'text/csv'})

    deferred = threads.deferToThread(submit)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 200
    assert response.content == json.dumps([
        {"type": "info", "message": "Received header fields ['Runtime', 'BatVolt', 'batPercent', 'Date', 'Time', 'Startflag', 'alt[ft]', 'Pressure[hpa]', 'SensorTemp[Deg]', 'QNH[hpa]', 'VAR[m/s]', 'Envelope Temp[Deg]', 'HDG[deg]', 'GS[kt]', 'GPS_Alt[m]', 'Lat[deg]', 'Lon[deg]']"},
        {"type": "info", "message": "Received #2 readings"},
    ], indent=4).encode("utf-8")

    # Wait for the asynchronous processing to store both readings.
    # Proof that data arrived in InfluxDB with the timestamps from the payload.
    records = yield influx_sensors.wait_for_record_count(2)
    records.sort(key=lambda record: record['time'])
    assert records == [
        {
            'BatVolt': 4.0,
            'Envelope Temp[Deg]': 0.0,
            'GPS_Alt[m]': 0.0,
            'GS[kt]': 0.0,
            'HDG[deg]': 0.0,
            'Lat[deg]': 0.0,
            'Lon[deg]': 0.0,
            'Pressure[hpa]': 934.79,
            'QNH[hpa]': 1013.25,
            'Runtime': 5.0,
            'SensorTemp[Deg]': 17.03,
            'Startflag': 0.0,
            'VAR[m/s]': 0.0,
            'alt[ft]': 2213.7,
            'batPercent': 75.67,
            'time': '2021-09-21T07:21:55Z'
        },
        {
            'BatVolt': 4.0,
            'Envelope Temp[Deg]': 0.0,
            'GPS_Alt[m]': 0.0,
            'GS[kt]': 0.0,
            'HDG[deg]': 0.0,
            'Lat[deg]': 0.0,
            'Lon[deg]': 0.0,
            'Pressure[hpa]': 934.8,
            'QNH[hpa]': 1013.25,
            'Runtime': 6.0,
            'SensorTemp[Deg]': 17.15,
            'Startflag': 0.0,
            'VAR[m/s]': 0.0,
            'alt[ft]': 2213.5,
            'batPercent': 75.23,
            'time': '2021-09-21T07:21:56Z'
        },
    ]


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.mongodb
def test_http_csv_invalid(machinery, create_influxdb, reset_influxdb):
    """
    Submit invalid reading in CSV format to HTTP API
    and check for appropriate response.
    """

    # Submit an invalid measurement.
    deferred = threads.deferToThread(http_raw, settings.channel2_path_data, headers={"Content-Type": "text/csv"}, data="foobar")
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 400
    assert response.content == b"Could not process data, please supply field names via CSV header before sending readings"


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_empty(machinery):
    """
    Submit empty HTTP request to HTTP API and check for appropriate error response.
    """

    # Submit empty request.
    deferred = threads.deferToThread(http_raw, settings.channel_path_data, headers={"Content-Type": "application/json"}, data=None)
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 400
    assert response.content == b'Empty request body'


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_no_content_type(machinery):
    """
    Submit HTTP request without Content-Type to HTTP API and check for appropriate error response.
    """

    # Submit empty request.
    deferred = threads.deferToThread(http_raw, settings.channel_path_data, data="foobar")
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 415
    assert response.content == b'Unable to handle request without Content-Type'


@pytest_twisted.inlineCallbacks
@pytest.mark.http
def test_http_unknown_content_type(machinery):
    """
    Submit empty HTTP request to HTTP API and check for appropriate error response.
    """

    # Submit empty request.
    deferred = threads.deferToThread(http_raw, settings.channel_path_data, headers={"Content-Type": "foo/bar"}, data="bazqux")
    yield deferred

    # Check response.
    response = deferred.result
    assert response.status_code == 415
    assert response.content == b"Unable to handle Content-Type 'foo/bar'"
