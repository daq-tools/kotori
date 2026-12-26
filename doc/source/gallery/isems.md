---
orphan: true
---

```{include} ../_resources.md
```

(vendor-isems)=

# ISEMS

```{contents}
:depth: 1
:local: true
```

______________________________________________________________________

## About

[ISEMS] is the [Independent Solar Energy Mesh System], a software solution for
operating energy-autonomous solar routers in community mesh networks. The
project builds on the open-hardware [Freifunk OpenMPPT] solar charge controller
and was initiated by Freifunk in 2017.

The [ISEMS-ESP32] firmware runs on ESP32 microcontrollers connected to the
OpenMPPT charge controller over a serial link. It reads operating data from
the controller and submits JSON telemetry over [MQTT] or HTTP. Kotori receives
the telemetry, stores it in a timeseries database, and provisions [Grafana]
dashboards for visualization.

:::{figure} https://www.isems.de/images/freifunk-mast-thf-klein.jpg
:align: center
:alt: ISEMS mobile solar node on Tempelhofer Feld
:width: 450px

ISEMS mobile solar node on Tempelhofer Feld
:::

## Hardware

The [OpenMPPT operators manual] describes the OpenMPPT and OpenMPPT-HP charge
controllers, their setup, and the integration with ESP32 telemetry nodes.

:::{list-table} OpenMPPT variants
:widths: 25 20 20 20 15
:header-rows: 1
:class: table-generous

* - Model
  - Solar module capacity
  - Open-circuit voltage
  - Consumer current
  - Notes
* - OpenMPPT
  - up to 100 Wp
  - up to 25 V
  - up to 7.5 A
  - Compact model
* - OpenMPPT-HP
  - up to 400 Wp
  - up to 45 V
  - up to 25 A
  - Heat-sink thermal monitoring
:::

:::{figure} https://www.isems.de/images/freifunk-mppt-innen.jpg
:align: center
:alt: Freifunk OpenMPPT solar controller
:width: 450px

Freifunk OpenMPPT solar controller
:::

## Telemetry

The ISEMS firmware submits telemetry from the serial-connected charge
controller using its [telemetry implementation]. Configure the channel, node
identifier, and transport in `config.lua`:

```lua
telemetry_channel = "isems/testdrive/foobar/"
nodeid = "node-1"

-- MQTT telemetry
mqtt_enabled = true
mqtt_broker_host = "mqtt.example.org"
mqtt_broker_port = 1883

-- HTTP telemetry
http_enabled = false
telemetry_http_endpoint = "https://daq.example.org/api/"
```

With the example above, telemetry is published to the MQTT topic
`isems/testdrive/foobar/node-1/data.json`. When HTTP telemetry is enabled, it
is submitted to `https://daq.example.org/api/isems/testdrive/foobar/node-1/data`.

The stock telemetry payload includes the following fields:

:::{list-table} ISEMS telemetry fields
:widths: 35 65
:header-rows: 1
:class: table-generous

* - Field
  - Description
* - `timeToShutdown`
  - Configured auto-reboot timer.
* - `isPowerSaveMode`
  - Power-save mode flag.
* - `openCircuitVoltage`
  - Solar module open-circuit voltage.
* - `mppVoltage`
  - Maximum power point voltage.
* - `batteryVoltage`
  - Battery voltage.
* - `batteryChargeEstimate`
  - Estimated battery state of charge.
* - `batteryHealthEstimate`
  - Estimated battery health.
* - `batteryTemperature`
  - Battery temperature.
* - `lowVoltageDisconnectVoltage`
  - Low-voltage disconnect threshold.
* - `temperatureCorrectedVoltage`
  - Temperature-corrected battery voltage.
* - `rateBatteryCapacity`
  - Rated battery capacity in Ah.
* - `ratedSolarModuleCapacity`
  - Rated solar module capacity in Wp.
* - `latitude`, `longitude`
  - Configured node geolocation.
* - `status`
  - ISEMS [status code] or error bitfield.
:::

:::{note}
The stock telemetry payload does not include a timestamp field. Kotori records
the receive time unless the firmware adds a supported timestamp field such as
`time`.
:::

## System overview

```{graphviz} isems.dot
```

- The OpenMPPT charge controller performs maximum power point tracking for the
  solar module and manages battery charging.
- The ESP32 running ISEMS firmware reads operating data from the charge
  controller over a serial connection.
- ISEMS submits telemetry as JSON over MQTT or HTTP.
- Kotori receives telemetry from the `isems` realm and stores it in InfluxDB.
- Kotori provisions Grafana dashboards for instant visualization.

## Setup

### Kotori

Install Kotori with the DAQ and export extras:

```
pip install --user 'kotori[daq,export]'
```

Activate the [etc/examples/vendors/isems.ini] example configuration:

```
ln -sr /etc/kotori/examples/vendors/isems.ini /etc/kotori/apps-available/
ln -sr /etc/kotori/apps-available/isems.ini /etc/kotori/apps-enabled/
systemctl restart kotori
```

The configuration enables MQTT ingestion for the `isems` realm, HTTP-to-MQTT
forwarding, and data export. It is available at
[etc/examples/vendors/isems.ini].

### Usage

Publish an example telemetry payload over MQTT:

```
mosquitto_pub -h mqtt.example.org \
  -t isems/testdrive/foobar/node-1/data.json \
  -m '{"batteryVoltage": 13.2, "openCircuitVoltage": 21.4, "status": 0}'
```

Or submit it over HTTP:

```
http POST https://daq.example.org/api/isems/testdrive/foobar/node-1/data \
  batteryVoltage:=13.2 openCircuitVoltage:=21.4 status:=0
```

## References

- [ISEMS website](https://www.isems.de/)
- [ISEMS-ESP32 firmware repository](https://github.com/ISEMS/ISEMS-ESP32)
- [OpenMPPT operators manual](http://elektrad.info/download/APC-FF-ESP32-OpenMPPT/FF-ESP32-OpenMPPT-OpenMPPT-HP-Manual-v1.3-12-21-2022.pdf)
- [Hiveeyes forum announcement](https://community.hiveeyes.org/t/diy-mppt-foss-und-oshw-solar-bleiakku-lader/427/14)

[freifunk openmppt]: https://github.com/ISEMS/ISEMS-ESP32/tree/master/FF-ESP32-OPENMPPT-HARDWARE
[independent solar energy mesh system]: https://www.isems.de/en/
[isems]: https://www.isems.de/
[isems-esp32]: https://github.com/ISEMS/ISEMS-ESP32
[etc/examples/vendors/isems.ini]: https://github.com/daq-tools/kotori/blob/main/etc/examples/vendors/isems.ini
[openmppt operators manual]: http://elektrad.info/download/APC-FF-ESP32-OpenMPPT/FF-ESP32-OpenMPPT-OpenMPPT-HP-Manual-v1.3-12-21-2022.pdf
[status code]: https://www.isems.de/documentation/codes
[telemetry implementation]: https://github.com/ISEMS/ISEMS-ESP32/blob/master/LUA/ff-esp32-openmppt/telemetry.lua
