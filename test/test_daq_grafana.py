# -*- coding: utf-8 -*-
# (c) 2020-2023 Andreas Motl <andreas@getkotori.org>
import logging

import pytest
import pytest_twisted

from test.settings.mqttkit import settings, grafana
from test.util import mqtt_json_sensor, wait_for

logger = logging.getLogger(__name__)


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
@pytest.mark.influxdb
def test_mqtt_influxdb_grafana_single(machinery, create_influxdb, reset_influxdb, reset_grafana):
    """
    Publish single reading in JSON format to MQTT broker and proof that a
    corresponding InfluxDB datasource and a dashboard was created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking dashboard layout')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.influx_measurement_sensors
    assert 'temperature' in target['query'] or 'humidity' in target['query']


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
@pytest.mark.influxdb2
def test_mqtt_influxdb2_grafana_single(
        machinery_influxdb2, create_influxdb2, reset_influxdb2, reset_grafana_influxdb2):
    """
    Publish single reading in JSON format to MQTT broker and proof that a
    corresponding InfluxDB 2.x datasource and a dashboard was created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt3_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influxdb2_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana3_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking dashboard layout')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.influxdb2_measurement_sensors
    assert 'from(bucket: "{}")'.format(settings.influxdb2_database) in target['query']
    assert 'temperature' in target['query'] or 'humidity' in target['query']


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
@pytest.mark.influxdb3
def test_mqtt_influxdb3_grafana_single(
        machinery_influxdb3, create_influxdb3, reset_influxdb3, reset_grafana_influxdb3):
    """
    Publish single reading in JSON format to MQTT broker and proof that a
    corresponding InfluxDB 3.x datasource and a dashboard was created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt4_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influxdb3_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana4_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking dashboard layout')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.influxdb3_measurement_sensors
    assert 'FROM "foo_bar_sensors"' in target['query']
    assert '"temperature"' in target['query'] or '"humidity"' in target['query']


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
@pytest.mark.cratedb
def test_mqtt_cratedb_grafana_single(machinery_cratedb, reset_cratedb, reset_grafana_cratedb):
    """
    Publish single reading in JSON format to MQTT broker and proof that a
    corresponding CrateDB datasource and a dashboard was created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt2_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.cratedb_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana2_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking dashboard layout')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.cratedb_measurement_sensors
    assert target['rawSql'] == \
           'SELECT $__timeGroupAlias(time, $__interval), MEAN(fields[\'humidity\']) AS "humidity" ' \
           'FROM "mqttkit_2_itest"."foo_bar_sensors" WHERE $__timeFilter(time) GROUP BY 1 ORDER BY 1'


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
def test_mqtt_to_grafana_update_panel(machinery, create_influxdb, reset_influxdb, reset_grafana):
    """
    Publish two subsequent readings in JSON format to MQTT broker and proof
    that a corresponding datasource and a dashboard was first created and
    then updated in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Retrieving dashboard')
    dashboard_name = settings.grafana_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))

    logger.info('Grafana: Checking measurement of first target')
    target = dashboard['rows'][0]['panels'][0]['targets'][0]
    assert target['measurement'] == settings.influx_measurement_sensors

    logger.info('Grafana: Checking panel fields after creation')
    assert grafana.get_field_names(dashboard_name=dashboard_name, panel_index=0) == ["humidity", "temperature"]

    # Submit another measurement, without timestamp.
    data = {
        'pressure': 1024,
    }
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    logger.info('Grafana: Checking panel fields after update')
    yield wait_for(lambda: grafana.get_field_names(dashboard_name=dashboard_name, panel_index=0) == ["humidity", "pressure", "temperature"])
    assert grafana.get_field_names(dashboard_name=dashboard_name, panel_index=0) == ["humidity", "pressure", "temperature"]


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
def test_mqtt_to_grafana_two_panels(machinery, create_influxdb, reset_influxdb, reset_grafana):
    """
    Publish two subsequent readings to two different topics and proof that a
    corresponding datasource and a dashboard with two panels has been created
    in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    dashboard_name = settings.grafana_dashboards[0]

    logger.info('Grafana: Check number of panels after creation')
    yield wait_for(lambda: len(grafana.get_panels(dashboard_name)) == 1)
    assert len(grafana.get_panels(dashboard_name)) == 1

    # Submit measurement to another topic.
    yield mqtt_json_sensor(settings.mqtt_topic2_json, data)

    logger.info('Grafana: Check number of panels after creation')
    yield wait_for(lambda: len(grafana.get_panels(dashboard_name)) == 2)
    assert len(grafana.get_panels(dashboard_name)) == 2


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
def test_mqtt_to_grafana_two_dashboards(machinery, create_influxdb, reset_influxdb, reset_grafana):
    """
    Publish two subsequent readings to two different topics and proof that a
    corresponding datasource and two dashboards have been created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'humidity': 83.1,
    }
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Check dashboards after creation')
    yield wait_for(lambda: settings.grafana_dashboards[0] in grafana.get_dashboard_titles())
    titles = grafana.get_dashboard_titles()
    assert settings.grafana_dashboards[0] in titles
    assert settings.grafana_dashboards[1] not in titles

    # Submit measurement to another topic.
    yield mqtt_json_sensor(settings.mqtt_topic3_json, data)

    logger.info('Grafana: Check dashboards after update')
    yield wait_for(lambda: settings.grafana_dashboards[1] in grafana.get_dashboard_titles())
    titles = grafana.get_dashboard_titles()
    assert settings.grafana_dashboards[0] in titles
    assert settings.grafana_dashboards[1] in titles


@pytest_twisted.inlineCallbacks
@pytest.mark.grafana
def test_mqtt_to_grafana_bulk(machinery, create_influxdb, reset_influxdb, reset_grafana):
    """
    Publish multiple readings in JSON format to MQTT broker and proof
    that a corresponding datasource and a dashboard was created in Grafana.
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
            'voltage': 4.2,
        },
        {
            'weight': 10.10,
        },
    ]
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Checking dashboard')
    dashboard_name = settings.grafana_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))
    targets = dashboard['rows'][0]['panels'][0]['targets']

    # Validate table name.
    assert targets[0]['measurement'] == settings.influx_measurement_sensors

    # Validate field names.
    fields = set()
    for target in targets:
        fields.add(target["fields"][0]["name"])
    assert fields == set(["temperature", "humidity", "weight", "voltage"])

    # Submit another bulk payload with an additional field.
    data = [
        {
            'temperature': 21.42,
            'pressure': 1024,
        },
    ]
    yield mqtt_json_sensor(settings.mqtt_topic_json, data)

    # Proof that Grafana adds the new field to the existing panel.
    expected_fields = ["humidity", "pressure", "temperature", "voltage", "weight"]
    logger.info('Grafana: Checking panel fields after bulk update')
    yield wait_for(lambda: grafana.get_field_names(dashboard_name=dashboard_name, panel_index=0) == expected_fields)
    assert grafana.get_field_names(dashboard_name=dashboard_name, panel_index=0) == expected_fields
