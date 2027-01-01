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

## Hydro2Motion

The [Hydro2Motion] team used Kotori as the telemetry platform for their fuel
cell powered vehicle at the [Shell Eco-marathon europe] 2015 in Rotterdam.
{ref}`Read more... <vendor-hydro2motion>`

## Open Hive

The Open Hive project is developing a low-power beehive monitoring appliance
based on GPRS telemetry, open source and open hardware.
{ref}`Read more... <vendor-openhive>`

## Hiveeyes

The Hiveeyes project is developing a flexible beehive monitoring infrastructure
platform and toolkit based on affordable hardware, wireless telemetry, and
modern software.
{ref}`Read more... <vendor-hiveeyes>`

## luftdaten.info

A DIY citizen science air quality monitoring platform based on open source
software and open hardware.
{ref}`Read more... <vendor-luftdaten-info>`

## WeeWX

[WeeWX] is a popular, free, open source weather station data collection
software used with Kotori, MQTT, InfluxDB, and Grafana.
{ref}`Read more... <vendor-weewx>`

## ISEMS

ISEMS is the Independent Solar Energy Mesh System for operating
energy-autonomous solar routers in community mesh networks.
{ref}`Read more... <vendor-isems>`

## LST Mbed Binary

The Labor für Systemtechnik at the Munich University of Applied Sciences uses a
binary data telemetry format based on the schema of C structs.
{ref}`Read more... <vendor-lst>`

## Arduino firmware builder

Automate builds of Arduino projects to serve custom firmware images.
{ref}`Read more... <firmware-builder>`

## MPP-Solar

Monitor MPP-Solar and compatible solar inverter/chargers with Kotori. The
`mpp-solar` Python library communicates with the inverter over USB, serial, or
Bluetooth and publishes flat JSON telemetry to MQTT for ingestion by Kotori.
{ref}`Read more... <vendor-mpp-solar>`

## GPSLogger for Android

Log GPS positions from Android phones to Kotori with the custom URL feature of
GPSLogger for Android.
{ref}`Read more... <decoder-gps-logger-for-android>`

## iLaundry

Integrate BeagleBone Black GPIO ports with a distributed node environment based
on WAMP.
{ref}`Read more... <vendor-ilaundry>`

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
