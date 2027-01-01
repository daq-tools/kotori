```{include} _resources.md
```

(kotori)=
(kotori-readme)=

# Kotori

:::{div} sd-text-muted
Telemetry data acquisition and sensor networks for humans.
:::

Kotori is a multi-channel, multi-protocol telemetry data acquisition and graphing
toolkit for [time series] data processing, also known as a [data historian]. It
collects measurement data from sensors, devices, and other data sources over
[MQTT], [HTTP], [UDP], and other protocols, stores it in time-series databases,
and provides data export and [Grafana] dashboards.

## Why Kotori

Kotori is assembled from industry-grade free and open-source software such as
[Grafana], [Mosquitto], [CrateDB], and [InfluxDB]. It is written in [Python]
and uses the [Twisted] networking library.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Multi-protocol acquisition
Receive telemetry over MQTT, HTTP, UDP, WebSocket, and other protocols using a
shared channel addressing model.
:::

:::{grid-item-card} Built-in adapters
Decode device- and vendor-specific payloads from integrations such as Airrohr,
Tasmota, Fine Offset (FOSHK), and The Things Stack.
:::

:::{grid-item-card} Time-series storage
Persist data in CrateDB, InfluxDB, or MongoDB with configurable tags and
retention-aware schemas.
:::

:::{grid-item-card} Grafana dashboards
Provision Grafana dashboards automatically as telemetry arrives on new
channels.
:::

:::{grid-item-card} Flexible data export
Export tabular, hierarchical, and plotted data through HTTP in CSV, JSON,
HTML, XLSX, HDF5, NetCDF, and image formats.
:::

:::{grid-item-card} Ready-to-run toolkit
Run Kotori from a distribution package, container image, or Python package,
with configuration blueprints for common deployments.
:::
::::

## Get started

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Installation
:link: /install/index
:link-type: doc
Install Kotori from a distribution package, container image, or PyPI and set up
the foundation services.
:::

:::{grid-item-card} Introduction
:link: /about/index
:link-type: doc
Learn about the scenarios Kotori supports and the technologies it builds on.
:::

:::{grid-item-card} Basic example with MQTT
:link: /start/basic-mqtt
:link-type: doc
Configure an application, submit a telemetry packet, and inspect the Grafana
dashboard.
:::

:::{grid-item-card} Basic example with HTTP
:link: /start/basic-http
:link-type: doc
Submit the same telemetry packet over HTTP and explore the resulting data.
:::
::::

## Explore the handbook

- {ref}`Data acquisition <data-acquisition>` covers the MQTT, HTTP, and UDP
  protocols, events, timestamps, and binary payload formats.
- {ref}`Data export <data-export>` describes the HTTP export API and output
  formats.
- {ref}`Configuration <application-basic>` explains configuration files and
  application blueprints.
- {ref}`Databases <databases>` lists the supported database adapters.
- {ref}`Integrations <integrations>` lists device and platform decoders.
- {ref}`Clients <clients>` provides client libraries and full examples.
- {ref}`FAQ <kotori-faq>` answers common questions.
- {ref}`Gallery <kotori-examples>` shows real-world deployments.

## Project

Kotori is licensed under the terms of the GNU Affero General Public License and
the European Union Public Licence, see {ref}`kotori-license`. Thanks to all
{ref}`contributors <kotori-contributors>` and the maintainers of the projects
Kotori builds upon.

```{toctree}
:caption: Start
:maxdepth: 1
:hidden:
start/index
install/index
about/index
gallery/index
```

```{toctree}
:caption: Handbook
:maxdepth: 1
:hidden:
handbook/index
database/index
integration/index
client/index
faq/index
```

```{toctree}
:caption: Project
:maxdepth: 1
:hidden:
project/index
development/index
```
