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

Some example scenarios where the system has been and is used for data acquisition and -visualization.

```{toctree}
:hidden:
:maxdepth: 1

hydro2motion
openhive
hiveeyes
luftdaten.info/index
weewx
isems
lst
firmware
mpp-solar
```

## Hydro2Motion

::::{container} pull-left basic-hero

:::{container} legroom-md
The [Hydro2Motion] team used Kotori as the telemetry platform for their fuel
cell powered vehicle at the [Shell Eco-marathon europe] 2015 in Rotterdam.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-hydro2motion>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.getkotori.org/2016-09-14_hydro2motion-logo.png
:align: center
:alt: Hydro2Motion Logo
:target: http://www.hydro2motion.de/
:width: 300px
:::
:::

{{ clearfix }}

## Open Hive

::::{container} pull-left basic-hero

:::{container} legroom-md
The Open Hive project is developing a low-power beehive monitoring appliance
based on GPRS telemetry. Open source and open hardware.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-openhive>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.hiveeyes.org/2016-05-25_openhive-seeeduino-stalker-gprsbee.jpg
:align: center
:alt: Open Hive GPRS telemetry node
:target: http://open-hive.org/
:width: 300px
:::
:::

{{ clearfix }}

## Hiveeyes

::::{container} pull-left basic-hero

:::{container} legroom-md
The people of the Hiveeyes project are developing a flexible beehive
monitoring infrastructure platform and toolkit based on affordable hardware,
wireless telemetry, and modern software.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-hiveeyes>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.getkotori.org/2016-10-31_hiveeyes-website.jpg
:align: center
:alt: Hiveeyes Website
:target: https://hiveeyes.org/
:width: 300px
:::
:::

{{ clearfix }}

## luftdaten.info

::::{container} pull-left basic-hero

:::{container} legroom-md
A DIY citizen science air quality monitoring platform based on open source
software and open hardware, with data collected through [Luftdatenpumpe].
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-luftdaten-info>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-logo.png
:align: center
:alt: luftdaten.info Logo
:target: https://luftdaten.info/
:width: 300px
:::
:::

{{ clearfix }}

## WeeWX

::::{container} pull-left basic-hero

:::{container} legroom-md
[WeeWX] is a popular, free, open source weather station data collection
software used with Kotori, MQTT, InfluxDB, and Grafana.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-weewx>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.getkotori.org/2017-05-05_weewx-logo.png
:align: center
:alt: WeeWX Logo
:target: http://www.weewx.com/
:width: 300px
:::
:::

{{ clearfix }}

## ISEMS

::::{container} pull-left basic-hero

:::{container} legroom-md
ISEMS is the Independent Solar Energy Mesh System for operating
energy-autonomous solar routers in community mesh networks, using ESP32
telemetry nodes that submit operating data to Kotori over MQTT or HTTP.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-isems>`
:::
::::

:::{container} pull-right
:::{figure} https://www.isems.de/images/freifunk-mast-thf-klein.jpg
:align: center
:alt: ISEMS mobile solar node
:target: https://www.isems.de/
:width: 300px
:::
:::

{{ clearfix }}

## LST Mbed Binary

::::{container} pull-left basic-hero

:::{container} legroom-md
The [Labor für Systemtechnik] at the [Munich University of Applied Sciences]
uses a binary data telemetry format based on the schema of C structs.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-lst>`
:::
::::

:::{container} pull-right
:::{figure} https://ptrace.getkotori.org/2017-05-05_muas-logo.jpg
:align: center
:alt: Munich University of Applied Sciences Website
:target: https://www.hm.edu/en/
:width: 300px
:::
:::

{{ clearfix }}

## Arduino firmware builder

::::{container} pull-left basic-hero

:::{container} legroom-md
Automate builds of Arduino projects to serve custom firmware images for
Hiveeyes sensor nodes.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <firmware-builder>`
:::
::::

:::{container} pull-right
:::{figure} https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/logo/arduino-community-logo.svg
:align: center
:alt: Arduino community logo
:target: https://www.arduino.cc/
:width: 240px
:::
:::

{{ clearfix }}

## MPP-Solar

::::{container} pull-left basic-hero

:::{container} legroom-md
Monitor MPP-Solar and compatible solar inverter/chargers with Kotori. The
`mpp-solar` Python library publishes flat JSON telemetry to MQTT for ingestion
by Kotori.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-mpp-solar>`
:::
::::

:::{container} pull-right
:::{figure} https://user-images.githubusercontent.com/12121759/115256978-b2b04a80-a0fd-11eb-8ab5-8c88e45a38bd.png
:align: center
:alt: MPP Solar all-in-one inverter
:target: https://github.com/daq-tools/kotori/issues/50
:width: 300px
:::
:::

{{ clearfix }}
