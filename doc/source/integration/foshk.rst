.. include:: ../_resources.rst

.. _integration-foshk:
.. _foshk-decoder:
.. _decoder-foshk:

#########################
Fine Offset (FOSHK)
#########################


*****
About
*****

Receive and record telemetry data from weather stations and gateways manufactured by
`Shenzhen Fine Offset Electronics Co., Ltd.`_ (FOSHK) through the :ref:`HTTP <daq-http>`
data acquisition interface. Fine Offset equipment is sold under multiple brands,
including `Ambient Weather`_, `Ecowitt`_, and `Froggit`_.

Kotori detects payloads containing the ``PASSKEY`` and ``stationtype`` fields, and
decodes them using `ecowitt2mqtt`_. The decoder converts readings from
imperial to metric units and adds calculated values such as dew point, feels-like
temperature, frost point, and heat index. The ``PASSKEY`` field is removed before
the data is processed further, so it is not stored.

.. figure:: https://ambientweather.com/media/catalog/product/a/w/aw-ws-2000.jpg
    :alt: Ambient Weather WS-2000 weather station
    :width: 300px

    Example: Ambient Weather WS-2000 weather station


*****
Setup
*****

Install Kotori with the ``daq-fineoffset`` extra::

    pip install --user 'kotori[daq,daq-fineoffset]'


***************
Gateway setup
***************

Configure the weather station gateway to submit measurements to Kotori using the
Ecowitt custom upload protocol, which sends an HTTP POST request with content type
``application/x-www-form-urlencoded``.

.. note::

    Kotori currently decodes payloads submitted in the Ecowitt custom upload
    format. Consoles using the native Ambient Weather protocol, which submits
    readings as GET query parameters, are not decoded directly.

Use these settings on the gateway:

.. list-table:: Gateway settings
    :widths: 30 70
    :header-rows: 1
    :class: table-generous

    * - Setting
      - Value

    * - **Protocol**
      - Ecowitt (customized)

    * - **Server / Host**
      - ``daq.example.org``

    * - **Path**
      - ``/api/<channel>/data``

    * - **Port**
      - ``443`` for HTTPS or ``80`` for HTTP

    * - **Upload interval**
      - ``60`` seconds, or any other interval

By example, for the channel ``mqttkit-1/testdrive/area-42/node-1``, enter::

    Path: /api/mqttkit-1/testdrive/area-42/node-1/data


*******
Example
*******

Submit an example payload to the HTTP data acquisition endpoint::

    http --form POST https://daq.example.org/api/mqttkit-1/testdrive/area-42/node-1/data \
        PASSKEY=B950C \
        stationtype=EasyWeatherPro_V5.0.6 \
        model=HP1000SE-PRO_Pro_V1.8.5 \
        dateutc='2023-02-20 16:02:19' \
        tempf=48.4 \
        humidity=80 \
        windspeedmph=1.12

Kotori decodes this payload and stores metric readings, for example ``temp`` as
about ``9.11`` degrees Celsius and ``windspeed`` as about ``1.80`` meters per second.
It preserves the timestamp from ``dateutc`` as the reading timestamp, adds calculated
fields like ``dewpoint`` and ``feelslike``, and omits ``PASSKEY``, ``stationtype``,
``model``, and ``dateutc`` from the stored reading.

The resulting enriched payload looks like this::

    {
      "temp": 9.11111111111111,
      "humidity": 80.0,
      "windspeed": 1.8024652800000003,
      "beaufortscale": 1,
      "dewpoint": 5.846942096976985,
      "feelslike": 9.11111111111111,
      "frostpoint": 4.706401162443284,
      "frostrisk": "No risk",
      "heatindex": 8.166666666666668,
      "humidex": 9,
      "humidex_perception": "Comfortable",
      "humidityabs": 7.101409765339333,
      "relative_strain_index": null,
      "relative_strain_index_perception": null,
      "simmerindex": null,
      "simmerzone": null,
      "thermalperception": "Dry",
      "windchill": null,
      "timestamp": "2023-02-20T16:02:19Z"
    }


.. _Ambient Weather: https://ambientweather.com/
.. _Ecowitt: https://www.ecowitt.com/
.. _Froggit: https://www.froggit.de/
.. _Shenzhen Fine Offset Electronics Co., Ltd.: https://www.foshk.com/
.. _ecowitt2mqtt: https://github.com/bachya/ecowitt2mqtt
