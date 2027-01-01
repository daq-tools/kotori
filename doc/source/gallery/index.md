---
myst:
  html_meta:
    "description lang=en": Kotori data acquisition and graphing toolkit
    "description lang=de": Kotori Toolkit zur Datenerfassung und Visualisierung
    "description lang=es": Kotori adquisición de datos y conjunto de herramientas gráficas
    "description lang=fr": Kotori acquisition de données et boîte à outils graphiques
    "keywords lang=en": >-
      data acquisition, daq, graphing, toolkit, telemetry, chart recorder,
      time series, sensor data, sensor network, daq, data logger, measurement,
      environmental monitoring, nature conservation, citizen science, test
      benches, Internet of Things
    "keywords lang=de": >-
      Datenerfassung, Visualisierung, Toolkit, Telemetrie, Messschreiber,
      Zeitserie, Sensordaten, Sensornetzwerk, Datenlogger, Meßdaten,
      Umweltsensorik, Naturschutz, Teststände, Industrie 4.0
    "keywords lang=es": adquisición de datos, gráficas, conjunto de herramientas, telemetría
    "keywords lang=fr": acquisition de données, graphiques, boîte à outils, télémétrie
    "keywords": >-
      m2m, iot, mqtt, wamp, http, rest, udp, binary struct, Kotori, Grafana,
      CrateDB, InfluxDB, Mosquitto, MongoDB, XMPP, SMTP
---

```{include} ../_resources.md
```

(kotori-applications)=
(kotori-examples)=
(kotori-gallery)=

# Gallery

Example scenarios where Kotori is used for telemetry data acquisition,
processing, and visualization.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Hydro2Motion
:link: /gallery/hydro2motion
:link-type: doc
Telemetry platform for the fuel-cell powered vehicle at Shell Eco-marathon
Europe 2015 in Rotterdam.
:::

:::{grid-item-card} Open Hive
:link: /gallery/openhive
:link-type: doc
Low-power beehive monitoring appliance based on GPRS telemetry, open source and
open hardware.
:::

:::{grid-item-card} Hiveeyes
:link: /gallery/hiveeyes
:link-type: doc
Flexible beehive monitoring infrastructure based on affordable hardware,
wireless telemetry, and modern software.
:::

:::{grid-item-card} luftdaten.info
:link: /gallery/luftdaten.info/index
:link-type: doc
DIY citizen science air quality monitoring platform based on open source
software and open hardware.
:::

:::{grid-item-card} WeeWX
:link: /gallery/weewx
:link-type: doc
Weather station data collection with WeeWX, MQTT, InfluxDB, and Grafana.
:::

:::{grid-item-card} ISEMS
:link: /gallery/isems
:link-type: doc
Telemetry for energy-autonomous solar routers in Freifunk community mesh
networks.
:::

:::{grid-item-card} LST Mbed Binary
:link: /gallery/lst
:link-type: doc
Binary C struct telemetry from the Labor für Systemtechnik at the Munich
University of Applied Sciences.
:::

:::{grid-item-card} Arduino firmware builder
:link: /gallery/firmware
:link-type: doc
Automated builds of custom Arduino firmware images for Hiveeyes sensor nodes.
:::

:::{grid-item-card} MPP-Solar
:link: /gallery/mpp-solar
:link-type: doc
Monitor MPP-Solar and compatible solar inverter/chargers through MQTT.
:::

:::{grid-item-card} GPSLogger for Android
:link: /gallery/gps-logger-for-android
:link-type: doc
Log GPS positions from Android phones to Kotori with the custom URL feature.
:::

:::{grid-item-card} iLaundry
:link: /gallery/ilaundry
:link-type: doc
Integrate BeagleBone Black GPIO ports with a distributed WAMP node
environment.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
hydro2motion
openhive
hiveeyes
luftdaten.info/index
weewx
isems
lst
firmware
mpp-solar
gps-logger-for-android
ilaundry
```
