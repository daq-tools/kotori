.. include:: ../../../_resources.rst

.. _daq-mqtt:

####
MQTT
####


************
Introduction
************
Measurement readings can be acquired through MQTT using JSON.


*****
Setup
*****
Please have a look at :ref:`application-mqttkit` about how to configure a MQTT application.


**************
Basic examples
**************
.. highlight:: bash

Setup "mosquitto_pub"::

    aptitude install mosquitto-clients

Define where to send data to::

    export MQTT_BROKER=localhost
    export MQTT_TOPIC=mqttkit-1/testdrive/area-42/node-1


Single readings
===============
Publish single sensor readings::

    mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/data/temperature -m '42.84'


Multiple readings
=================
Publish multiple sensor readings within a single measurement using JSON::

    mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/data.json -m '{"temperature": 42.84, "humidity": 83}'


.. _daq-mqtt-with-timestamp:

Readings with timestamp
=======================
Publish sensor reading with timestamp in `ISO 8601`_ format::

    mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/data.json -m '{"time": "2016-12-07T17:30:15Z", "temperature": 42.84, "humidity": 83}'

See also the whole list of :ref:`daq-timestamp-formats`.


.. _daq-mqtt-bulk:

Bulk readings
=============
Publish multiple readings as a JSON array of objects. Each reading may provide
its own fields and optional timestamp::

    DATA='[{"time": 1614534635, "temperature": 45.2, "humidity": 83.1}, {"time": 1614534660, "temperature": 45.3, "humidity": 83.2}]'
    echo "$DATA" | mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/data.json -l

Readings within the array may have different fields. See also
:ref:`daq-mqtt-with-timestamp` and :ref:`daq-timestamp-formats`.


.. _daq-mqtt-compact-json:

Bulk readings in compact JSON format
====================================
Publish multiple readings in compact JSON format using timestamps as keys.
Send the payload to the MQTT topic suffix ``/tc.json``. Each timestamp is used
as the reading's timestamp::

    DATA='{"1611082554": {"temperature": 21.42, "humidity": 41.55}, "1611082568": {"temperature": 42.84, "humidity": 83.1}}'
    echo "$DATA" | mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/tc.json -l

Each reading may provide its own fields. Timestamps are interpreted as Unix
epoch values in seconds. See also :ref:`daq-mqtt-with-timestamp` and
:ref:`daq-timestamp-formats`.

.. note::
    Instead of submitting data to the ``/data.json`` MQTT topic suffix, this
    compact JSON format is decoded on the ``/tc.json`` topic suffix.
    ``"tc.json"`` means *timestamped compact JSON*.


.. _daq-mqtt-ndjson:

Bulk readings in NDJSON format
==============================
Publish multiple readings as Newline Delimited JSON (NDJSON), with one JSON
object per line, to the MQTT topic suffix ``/data.ndjson``. NDJSON is also known
as JSON Lines (JSONL) by some folks, see
`JSON streaming <https://en.wikipedia.org/wiki/JSON_streaming>`_ and
`jsonlines.org <https://jsonlines.org/>`_::

    printf '%s\n' \
      '{"temperature": 21.42, "humidity": 41.55}' \
      '{"temperature": 42.84, "humidity": 83.1}' | \
      mosquitto_pub -h $MQTT_BROKER -t $MQTT_TOPIC/data.ndjson -l

Readings within the NDJSON stream may have different fields. See also
:ref:`daq-mqtt-bulk` and :ref:`daq-timestamp-formats`.


Events
======
Events can be published to the MQTT topic suffix ``/event.json``.
`Grafana Annotations`_ will be created automatically. Read more
about it at :ref:`daq-mqtt-events`.



.. _daq-mqtt-csv:

**********
CSV format
**********
.. todo:: Not implemented yet.


****************************
Periodic acquisition example
****************************

Sawtooth
========
The characteristics of sawtooth signals (dynamic, slowly oscillating)
are convenient to generate measurement sensor readings and publish
telemetry data without having any hardware in place.

For getting started, please read about how to
:ref:`generate a dynamic, slowly oscillating sawtooth signal and publish it to MQTT <sawtooth-mqtt>`.


*****************
Language bindings
*****************
See :ref:`mqtt-libraries`.


***************
Troubleshooting
***************
.. seealso:: Please read about general :ref:`error-signalling` and :ref:`kotori-troubleshooting`.
