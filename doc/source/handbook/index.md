```{include} ../_resources.md
```

(handbook)=
(kotori-handbook)=

# Handbook

The handbook documents the protocols, APIs, configuration, and operational
tasks for running Kotori.

## Acquisition and export

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Data acquisition
:link: /handbook/acquisition/index
:link-type: doc
DAQ protocols, events, timestamp formats, error signalling, and serialization
formats.
:::

:::{grid-item-card} Data export
:link: /handbook/export/index
:link-type: doc
Export timeseries data as tabular, hierarchical, or plotted output through the
HTTP API.
:::
::::

## Configuration

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Configuration file
:link: /handbook/configuration/file
:link-type: doc
Understand the layout of the Kotori configuration file.
:::

:::{grid-item-card} Basic application
:link: /handbook/configuration/basic
:link-type: doc
Configure a basic telemetry application for local setups.
:::

:::{grid-item-card} MQTTKit application
:link: /handbook/configuration/mqttkit
:link-type: doc
Configure the MQTTKit application for wide-area and multi-node setups.
:::
::::

## Channel forwarders

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Channel forwarders
:link: /handbook/forwarder/index
:link-type: doc
Forward data between HTTP, MQTT, and other channels using forwarder
applications.
:::
::::

## Usage

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Running Kotori
:link: /handbook/usage/kotori
:link-type: doc
Run Kotori as a service, from a virtualenv, or inside tmux.
:::

:::{grid-item-card} Grafana
:link: /handbook/usage/grafana
:link-type: doc
Link and embed Grafana dashboards and panels and control time ranges.
:::

:::{grid-item-card} CrateDB
:link: /handbook/usage/cratedb
:link-type: doc
Get started with CrateDB and connect using the Admin UI or Crash.
:::

:::{grid-item-card} InfluxDB 1.x
:link: /handbook/usage/influxdb
:link-type: doc
Operate InfluxDB 1.x and query, back up, and import data.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
acquisition/index
export/index
configuration/file
configuration/basic
configuration/mqttkit
forwarder/index
usage/kotori
usage/grafana
usage/cratedb
usage/influxdb
```
