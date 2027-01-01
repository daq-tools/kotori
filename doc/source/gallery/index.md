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
mpp-solar
```

______________________________________________________________________

## Hydro2Motion

::::{container} pull-left

:::{figure} https://ptrace.getkotori.org/2016-09-14_hydro2motion-logo.png
:alt: Hydro2Motion Logo
:target: http://www.hydro2motion.de/
:::
::::

::::{container} pull-right width-60

:::{container} text-x-large legroom-sm
The [Hydro2Motion] team used Kotori as the telemetry platform for their fuel cell powered vehicle
at the [Shell Eco-marathon europe] 2015 in Rotterdam.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-hydro2motion>`
:::
::::

{{ clearfix }}

______________________________________________________________________

## Open Hive

::::{container} pull-left width-45

:::{container} text-larger legroom-sm
The Open Hive project is developing a low-power beehive monitoring
appliance based on GPRS telemetry. Open source and open hardware.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-openhive>`
:::
::::

::::{container} pull-right

:::{figure} https://ptrace.hiveeyes.org/2016-05-25_openhive-seeeduino-stalker-gprsbee.jpg
:alt: open-hive.org
:target: http://open-hive.org/
:width: 425px
:::
::::

{{ clearfix }}

______________________________________________________________________

## Hiveeyes

::::{container} pull-left width-45

:::{container} text-larger legroom-sm
The people of the Hiveeyes project are developing a flexible beehive monitoring infrastructure
platform and toolkit based on affordable hardware, wireless telemetry and modern software.
Open source, open hardware and a friendly community.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-hiveeyes>`
:::
::::

::::{container} pull-right

:::{figure} https://ptrace.getkotori.org/2016-10-31_hiveeyes-website.jpg
:alt: Hiveeyes Website
:target: https://hiveeyes.org/
:width: 450px
:::
::::

{{ clearfix }}

______________________________________________________________________

## luftdaten.info

::::{container} pull-left

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-logo.png
:alt: luftdaten.info Website
:target: https://luftdaten.info/
:::
::::

::::{container} pull-right width-60

:::{container} text-larger legroom-sm
A DIY Citizen Science air quality monitoring platform based on open source software and open hardware.
The idea is:

> Das OK Lab Stuttgart widmet sich mit dem Citizen Science Projekt luftdaten.info der Feinstaub­messung.
> Du und 299 Paten installieren selbst gebaute Messgeräte an der Außenwand ihres Hauses.
> Aus den übermittelten Daten generiert luftdaten.info eine sich ständig aktualisierende
> [Feinstaub-Karte][luftdaten.info map] für die gesamte Region.
> So wird Feinstaub sichtbar…
:::

:::{container}
:::{container} btn-outline text-x-large display-inline
{ref}`Read more... <vendor-luftdaten-info>`
:::

:::{container} btn-outline text-x-large display-inline
[Luftdatenpumpe]
:::
:::
::::

{{ clearfix }}

______________________________________________________________________

## WeeWX

::::{container} pull-left width-60

:::{container} text-larger legroom-sm
[WeeWX] is a popular, free, open source weather station data collection software.
It is written in Python and runs under most versions of Linux, as well as macOS, \*BSD, and Solaris.
Many users are running it on the Raspberry Pi.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-weewx>`
:::
::::

:::{container} pull-right
:::{container} align-center
:::{figure} https://ptrace.getkotori.org/2017-05-05_weewx-logo.png
:alt: WeeWX Logo
:target: http://www.weewx.com/
:::
:::
:::

{{ clearfix }}

______________________________________________________________________

## ISEMS

::::{container} pull-left

:::{figure} https://www.isems.de/images/freifunk-mast-thf-klein.jpg
:alt: ISEMS mobile solar node
:target: https://www.isems.de/
:width: 425px
:::
::::

::::{container} pull-right width-60

:::{container} text-larger legroom-sm
ISEMS is the Independent Solar Energy Mesh System for operating
energy-autonomous solar routers in community mesh networks. It combines the
open-hardware Freifunk OpenMPPT solar charge controller with ESP32 telemetry
nodes that submit operating data to Kotori over MQTT or HTTP.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-isems>`
:::
::::

{{ clearfix }}

______________________________________________________________________

## LST Mbed Binary

::::{container} pull-left

:::{figure} https://ptrace.getkotori.org/2017-05-05_muas-logo.jpg
:alt: Munich University of Applied Sciences Website
:target: https://www.hm.edu/en/
:::
::::

::::{container} pull-right width-60

:::{container} text-larger legroom-sm
The [Labor für Systemtechnik] at the [Munich University of Applied Sciences]
uses a binary data telemetry format based on the schema of C structs.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-lst>`
:::
::::

{{ clearfix }}

______________________________________________________________________

## Arduino firmware builder

::::{container} pull-left width-60

:::{container} text-larger legroom-sm
Automate builds of Arduino projects to serve custom firmware images.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <firmware-builder>`
:::
::::

::::{container} pull-right

:::{figure} https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/logo/arduino-community-logo.svg
:alt: Arduino community logo
:target: https://www.arduino.cc/
:width: 240px
:::
::::

{{ clearfix }}

______________________________________________________________________

## MPP-Solar

::::{container} pull-left

:::{figure} https://user-images.githubusercontent.com/12121759/115256978-b2b04a80-a0fd-11eb-8ab5-8c88e45a38bd.png
:alt: MPP Solar all-in-one inverter
:target: https://github.com/daq-tools/kotori/issues/50
:width: 425px
:::
::::

::::{container} pull-right width-60

:::{container} text-larger legroom-sm
Monitor MPP-Solar and compatible solar inverter/chargers with Kotori. The
`mpp-solar` Python library communicates with the inverter over USB, serial, or
Bluetooth and publishes flat JSON telemetry to MQTT for ingestion by Kotori.
:::

:::{container} btn-outline text-x-large
{ref}`Read more... <vendor-mpp-solar>`
:::
::::

{{ clearfix }}

[luftdaten.info map]: https://deutschland.maps.sensor.community/
