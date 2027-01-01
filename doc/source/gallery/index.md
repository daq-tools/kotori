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
mpp-solar
lst
firmware
```

## Hydro2Motion

::::{container} pull-left basic-hero

:::{container} legroom-md
The [Hydro2Motion] team used Kotori as the telemetry platform for their fuel
cell powered vehicle at the [Shell Eco-marathon europe] 2015 in Rotterdam.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-hydro2motion>`
[Project home](https://www.hydro2motion.com/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.hydro2motion.com/">
    <span class="hb hb-md hb-google-plus">
        <i class="fa fa-car"></i>
    </span>
</a>
```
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
[Project home](http://open-hive.org/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="http://open-hive.org/">
    <span class="hb hb-md hb-linkedin">
        <i class="fa fa-bug"></i>
    </span>
</a>
```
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
[Project home](https://hiveeyes.org/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://hiveeyes.org/">
    <span class="hb hb-md hb-xing">
        <i class="fa fa-leaf"></i>
    </span>
</a>
```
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
[Project home](https://luftdaten.info/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://luftdaten.info/">
    <span class="hb hb-md hb-google-plus">
        <i class="fa fa-wind"></i>
    </span>
</a>
```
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
[Project home](https://www.weewx.com/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.weewx.com/">
    <span class="hb hb-md hb-linkedin">
        <i class="fa fa-cloud-sun"></i>
    </span>
</a>
```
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
[Project home](https://www.isems.de/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.isems.de/">
    <span class="hb hb-md hb-xing">
        <i class="fa fa-solar-panel"></i>
    </span>
</a>
```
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
[Project home](https://www.mppsolar.com/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.mppsolar.com/">
    <span class="hb hb-md hb-xing">
        <i class="fa fa-bolt"></i>
    </span>
</a>
```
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
[Project home](https://www.hm.edu/en/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.hm.edu/en/">
    <span class="hb hb-md hb-google-plus">
        <i class="fa fa-microchip"></i>
    </span>
</a>
```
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
[Project home](https://www.arduino.cc/)
:::
::::

:::{container} pull-right
```{raw} html
<a href="https://www.arduino.cc/">
    <span class="hb hb-md hb-linkedin">
        <i class="fa fa-code"></i>
    </span>
</a>
```
:::

{{ clearfix }}
