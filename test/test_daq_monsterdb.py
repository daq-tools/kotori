# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import functools
import logging

import pytest
import pytest_twisted
from twisted.internet import threads

from test.settings.mqttkit import settings, monsterdb_sensors, grafana
from test.util import http_get_data, http_json_sensor, mqtt_json_sensor, wait_for
from test.test_export import verify_export_general

logger = logging.getLogger(__name__)


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.monsterdb
def test_mqtt_to_monsterdb_json_single(machinery_monsterdb, reset_monsterdb):
    """
    Publish a single reading in JSON format to the MQTT broker and verify
    it is stored in MonsterDB.
    """
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt4_topic_json, data)

    record = yield monsterdb_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 83.1, u'temperature': 42.84}


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.monsterdb
def test_http_to_monsterdb_json_single(machinery_monsterdb, reset_monsterdb):
    """
    Submit a single reading in JSON format to the HTTP API and verify
    it is stored in MonsterDB.
    """
    data = {
        'temperature': 25.26,
        'humidity': 51.8,
    }
    deferred = threads.deferToThread(
        http_json_sensor, settings.io4_channel_path, data, 24645
    )
    yield deferred
    assert deferred.result.status_code == 200

    record = yield monsterdb_sensors.wait_for_record()
    del record['time']
    assert record == {u'humidity': 51.8, u'temperature': 25.26}


@pytest_twisted.inlineCallbacks
@pytest.mark.mqtt
@pytest.mark.monsterdb
def test_timestamp_rfc3339_monsterdb(machinery_monsterdb, reset_monsterdb):
    """
    Publish a reading with an RFC3339 timestamp and verify MonsterDB stores
    the normalized UTC timestamp.
    """
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
        'timestamp': '2020-03-10 03:38:37.937059000+01:00',
    }
    yield mqtt_json_sensor(settings.mqtt4_topic_json, data)

    record = yield monsterdb_sensors.wait_for_record()
    assert record == {
        u'time': u'2020-03-10T02:38:37.937059Z',
        u'humidity': 83.1,
        u'temperature': 42.84,
    }


@pytest_twisted.inlineCallbacks
@pytest.mark.http
@pytest.mark.export
@pytest.mark.monsterdb
def test_export_monsterdb_general(machinery_monsterdb, reset_monsterdb):
    """
    Submit a reading and verify data export from MonsterDB in all formats.
    """
    channel_path = settings.io4_channel_path
    http_submit = functools.partial(http_json_sensor, port=24645)
    http_fetch = functools.partial(http_get_data, port=24645)

    yield verify_export_general(
        channel_path, http_submit, http_fetch, sensors=monsterdb_sensors
    )


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
@pytest.mark.monsterdb
def test_mqtt_monsterdb_grafana_single(machinery_monsterdb, reset_monsterdb, reset_grafana_monsterdb):
    """
    Publish a single reading and verify Grafana provisions a MonsterDB
    datasource and dashboard.
    """
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt4_topic_json, data)

    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.monsterdb_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana4_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking dashboard layout')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.monsterdb_measurement_sensors
    assert 'temperature' in target['query'] or 'humidity' in target['query']
