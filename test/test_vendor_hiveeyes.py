# -*- coding: utf-8 -*-
# (c) 2020-2021 Andreas Motl <andreas@getkotori.org>
import json
import logging

import pytest
import pytest_twisted
from munch import Munch

from test.conftest import create_machinery
from test.util import mqtt_json_sensor, wait_for, InfluxWrapper, GrafanaWrapper

logger = logging.getLogger(__name__)


settings = Munch(
    influx_database='hiveeyes_itest',
    influx_measurement='site_box_sensors',
    mqtt_topic='hiveeyes/itest/site/box/data.json',
    grafana_username='admin',
    grafana_password='admin',
    grafana_dashboards=['hiveeyes-itest-site-box', 'hiveeyes-itest'],
)

influx = InfluxWrapper(database=settings.influx_database, measurement=settings.influx_measurement)
grafana = GrafanaWrapper(settings=settings)

machinery_hiveeyes = create_machinery('./etc/test/hiveeyes.ini')
create_influxdb_hiveeyes = influx.make_create_db()
reset_influxdb_hiveeyes = influx.make_reset_measurement()


@pytest.fixture(scope="function")
def reset_grafana_hiveeyes(machinery_hiveeyes):
    """
    Fixture to delete the Grafana datasources and dashboards for Hiveeyes.
    """
    grafana.reset(machinery_hiveeyes)


@pytest_twisted.inlineCallbacks
@pytest.mark.hiveeyes
def test_mqtt_to_grafana(machinery_hiveeyes, create_influxdb_hiveeyes, reset_influxdb_hiveeyes, reset_grafana_hiveeyes):
    """
    Publish a single reading in JSON format to MQTT and proof
    - it is stored in the InfluxDB database.
    - a corresponding datasource and dashboards have been created in Grafana.
    """

    # Submit a single measurement, without timestamp.
    data = {
        'temperature': 42.84,
        'weight': 33.33,
    }
    yield mqtt_json_sensor(settings.mqtt_topic, data)

    # Wait for the asynchronous processing to store the reading.
    record = yield influx.wait_for_record()
    del record['time']
    assert record == {u'temperature': 42.84, u'weight': 33.33}
    yield record

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Checking dashboards')
    for dashboard_name in settings.grafana_dashboards:
        dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))
        if 'rows' in dashboard:
            umbrella = dashboard['rows'][0]
        else:
            umbrella = dashboard
        target = umbrella['panels'][0]['targets'][0]
        #assert target['measurement'] == settings.influx_measurement
        assert 'temperature' in target['query'] or 'weight' in target['query']


@pytest_twisted.inlineCallbacks
@pytest.mark.hiveeyes
def test_mqtt_bulk_to_grafana(machinery_hiveeyes, create_influxdb_hiveeyes, reset_influxdb_hiveeyes, reset_grafana_hiveeyes):
    """
    Publish multiple readings in JSON format to MQTT and proof
    - they are stored in the InfluxDB database.
    - the corresponding datasources and dashboards have been provisioned in Grafana.
    """

    # Submit multiple measurements, with timestamps.
    data = [
        {
            'time': 1614534635,
            'temperature': 42.84,
            'weight': 33.33,
        },
        {
            'time': 1614534660,
            'temperature': 43.14,
            'weight': 33.55,
        },
    ]
    yield mqtt_json_sensor(settings.mqtt_topic, data)

    # Wait for the asynchronous processing to store both readings.
    records = yield influx.wait_for_record_count(2)
    for record in records:
        del record['time']
    records.sort(key=lambda record: record['temperature'])
    assert records == [
        {u'temperature': 42.84, u'weight': 33.33},
        {u'temperature': 43.14, u'weight': 33.55},
    ]

    # Proof that Grafana is well provisioned.
    logger.info('Grafana: Checking datasource')
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    logger.info('Grafana: Checking dashboards')
    for dashboard_name in settings.grafana_dashboards:
        yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))


@pytest_twisted.inlineCallbacks
@pytest.mark.hiveeyes
def test_mqtt_bulk_updates_grafana_dashboard(machinery_hiveeyes, create_influxdb_hiveeyes, reset_influxdb_hiveeyes, reset_grafana_hiveeyes):
    """
    Publish bulk readings with changing fields and proof that the Hiveeyes
    dashboard is provisioned again when a classified field is added.
    """

    # Submit a bulk payload without classified fields.
    data = [
        {
            'time': 1614534635,
            'voltage': 4.2,
        },
    ]
    yield mqtt_json_sensor(settings.mqtt_topic, data)
    yield influx.wait_for_record_count(1)
    yield wait_for(lambda: settings.influx_database in grafana.get_datasource_names())

    dashboard_name = settings.grafana_dashboards[0]
    dashboard = yield wait_for(lambda: grafana.get_dashboard_by_name(dashboard_name))
    assert 'temperature_inside' not in json.dumps(dashboard)

    # Submit another bulk payload that adds a classified temperature field.
    data = [
        {
            'time': 1614534660,
            'temperature_inside': 30.2,
        },
    ]
    yield mqtt_json_sensor(settings.mqtt_topic, data)
    yield influx.wait_for_record_count(2, require_complete=False)

    # Proof that Grafana updated the dashboard mapping.
    yield wait_for(lambda: 'temperature_inside' in json.dumps(grafana.get_dashboard_by_name(dashboard_name)))
    dashboard = grafana.get_dashboard_by_name(dashboard_name)
    assert 'temperature_inside' in json.dumps(dashboard)
