---
orphan: true
---

```{include} ../_resources.md
```

(vendor-mpp-solar)=

# MPP-Solar

```{contents}
:depth: 1
:local: true
```

______________________________________________________________________

## About

[MPP-Solar] manufactures off-grid solar inverter/chargers and solar charge
controllers such as the PIP-4048MS, IPS-4000WM, and LV5048. Compatible devices
are also sold under the Voltronic Axpert brand.

The [`mpp-solar` library] by John Blance ([@jblance]) communicates with these
devices over USB, serial, or Bluetooth and supports a wide range of protocols and
output processors. Its `json_mqtt` output publishes flat JSON telemetry to MQTT,
which Kotori ingests directly. No Kotori-specific decoder is required.

The real-world installation shown here follows @danb35's workshop setup:

- Eight 250 W solar panels on the workshop roof
- MPP Solar all-in-one 2.4 kW inverter/charger
- Eight 272 Ah LiFePO4 cells in series, with BMS
- USB connection to a virtual machine running `mpp-solar`, publishing to MQTT
  for Kotori running on another virtual machine

## Hardware

:::{figure} https://user-images.githubusercontent.com/12121759/115257383-091d8900-a0fe-11eb-81e0-7dcfa484a581.png
:align: center
:alt: Eight solar panels mounted on the workshop roof
:width: 500px

Eight 250 W solar panels on the workshop roof
:::

:::{figure} https://user-images.githubusercontent.com/12121759/115256978-b2b04a80-a0fd-11eb-8ab5-8c88e45a38bd.png
:align: center
:alt: MPP Solar all-in-one 2.4 kW inverter
:width: 500px

MPP Solar all-in-one 2.4 kW inverter
:::

:::{figure} https://user-images.githubusercontent.com/12121759/115257204-d8d5ea80-a0fd-11eb-9c02-50a9b4e13183.png
:align: center
:alt: Eight LiFePO4 battery cells in series
:width: 500px

Eight 272 Ah LiFePO4 battery cells in series, with BMS
:::

## System overview

```{graphviz} mpp-solar.dot
```

- Solar panels and battery are connected to the inverter/charger.
- The inverter is connected to a host running `mpp-solar` through USB or serial.
- `mpp-solar` polls the inverter and publishes JSON telemetry over MQTT.
- Kotori receives telemetry from the `mpp-solar` realm and stores it in InfluxDB.
- Kotori provisions Grafana dashboards for instant visualization.

## Telemetry

The `mpp-solar` package supports multiple inverter protocols and commands. For
example, protocol `PI18` and command `GS` return general status information.
Using the `json_mqtt` output processor publishes a single flat JSON object per
poll:

```json
{
  "grid_voltage": 23.2,
  "grid_frequency": 49.9,
  "ac_output_voltage": 223.2,
  "ac_output_frequency": 49.9,
  "ac_output_apparent_power": 971,
  "ac_output_active_power": 710,
  "output_load_percent": 19,
  "battery_voltage": 0.8,
  "battery_voltage_from_scc": 0.0,
  "battery_voltage_from_scc2": 0.0,
  "battery_discharge_current": 0,
  "battery_charging_current": 0,
  "battery_capacity": 0,
  "inverter_heat_sink_temperature": 44,
  "mppt1_charger_temperature": 0,
  "mppt2_charger_temperature": 0,
  "pv1_input_power": 520,
  "pv2_input_power": 0,
  "pv1_input_voltage": 194.1,
  "pv2_input_voltage": 0.0,
  "setting_value_configuration_state": "Nothing changed",
  "mppt1_charger_status": "charging",
  "mppt2_charger_status": "abnormal",
  "load_connection": "connect",
  "battery_power_direction": "donothing",
  "dc/ac_power_direction": "DC-AC",
  "line_power_direction": "input",
  "local_parallel_id": 0
}
```

:::{list-table} Common MPP-Solar telemetry fields
:widths: 45 55
:header-rows: 1
:class: table-generous

* - Field
  - Description
* - `grid_voltage`, `grid_frequency`
  - AC input voltage and frequency.
* - `ac_output_voltage`, `ac_output_frequency`
  - AC output voltage and frequency.
* - `ac_output_apparent_power`, `ac_output_active_power`
  - AC output apparent power (VA) and active power (W).
* - `output_load_percent`
  - Inverter output load percentage.
* - `battery_voltage`, `battery_voltage_from_scc`, `battery_voltage_from_scc2`
  - Battery voltage, including readings from solar charge controllers.
* - `battery_discharge_current`, `battery_charging_current`
  - Battery discharge and charging current.
* - `battery_capacity`
  - Battery state of charge percentage.
* - `inverter_heat_sink_temperature`
  - Inverter heat sink temperature.
* - `mppt1_charger_temperature`, `mppt2_charger_temperature`
  - MPPT charge controller temperatures.
* - `pv1_input_power`, `pv2_input_power`
  - PV input power in W.
* - `pv1_input_voltage`, `pv2_input_voltage`
  - PV input voltage.
* - `setting_value_configuration_state`
  - Configuration change indicator.
* - `mppt1_charger_status`, `mppt2_charger_status`
  - MPPT charger status text.
* - `load_connection`, `battery_power_direction`, `dc/ac_power_direction`, `line_power_direction`
  - Inverter operating state and power direction indicators.
* - `local_parallel_id`
  - Local parallel unit identifier.
:::

:::{note}
Kotori records the receive time because the `json_mqtt` payload does not contain
a timestamp. Non-numeric text fields are stored as strings and are skipped when
Kotori creates numeric Grafana panels.
:::

## Setup

### mpp-solar

Install the [`mpp-solar` package] (published on PyPI as `mppsolar`):

```
pip install mppsolar
```

Verify communication with the inverter using the `test` port:

```
mpp-solar -p test -P PI18 -c GS -o screen
```

### Kotori

Install Kotori with the DAQ and export extras:

```
pip install --user 'kotori[daq,export]'
```

Activate the [etc/examples/vendors/mpp-solar.ini] example configuration:

```
ln -sr /etc/kotori/examples/vendors/mpp-solar.ini /etc/kotori/apps-available/
ln -sr /etc/kotori/apps-available/mpp-solar.ini /etc/kotori/apps-enabled/
systemctl restart kotori
```

The configuration enables MQTT ingestion for the `mpp-solar` realm,
HTTP-to-MQTT forwarding, and data export. It is available at
[etc/examples/vendors/mpp-solar.ini].

## Usage

Publish inverter telemetry to Kotori via MQTT:

```
export MQTT_CHANNEL=mpp-solar/testdrive/area42/node1

mpp-solar -p /dev/hidraw1 -P PI18 -c GS -o json_mqtt \
  -q mqtt.example.org \
  --tag "${MQTT_CHANNEL}" \
  --mqtttopic data.json
```

The resulting topic is `mpp-solar/testdrive/area42/node1/data.json`. Use
`-q screen` instead of a broker to inspect the generated topic and payload
without publishing:

```
mpp-solar -p test -P PI18 -c GS -o json_mqtt \
  -q screen --tag mpp-solar/testdrive/area42/node1 --mqtttopic data.json
```

Schedule polling with cron, for example once per minute:

```
* * * * * /usr/local/bin/mpp-solar -p /dev/hidraw1 -P PI18 -c GS -o json_mqtt -q mqtt.example.org --tag mpp-solar/testdrive/area42/node1 --mqtttopic data.json
```

Alternatively, use `mpp-solar`'s configuration file and daemon mode for multiple
inverters or BMS devices. See the [mpp-solar usage documentation] for details.

## References

- [MPP-Solar](https://www.mppsolar.com/)
- [mpp-solar library](https://github.com/jblance/mpp-solar)
- [mpp-solar on PyPI](https://pypi.org/project/mppsolar/)
- [mpp-solar usage documentation](https://github.com/jblance/mpp-solar/blob/master/docs/usage.md)
- [Kotori issue GH-50](https://github.com/daq-tools/kotori/issues/50)

[@jblance]: https://github.com/jblance
[`mpp-solar` library]: https://github.com/jblance/mpp-solar
[`mpp-solar` package]: https://pypi.org/project/mppsolar/
[etc/examples/vendors/mpp-solar.ini]: https://github.com/daq-tools/kotori/blob/main/etc/examples/vendors/mpp-solar.ini
[mpp-solar usage documentation]: https://github.com/jblance/mpp-solar/blob/master/docs/usage.md
[mpp-solar]: https://www.mppsolar.com/
