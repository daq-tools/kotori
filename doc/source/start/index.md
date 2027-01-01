```{include} ../_resources.md
```

(start)=
(getting-started)=

# Get started

New to Kotori? {ref}`Install Kotori <kotori-setup>`, run a basic data
acquisition example, and then continue with the {ref}`handbook <handbook>` for
the protocols, databases, and integrations you need.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Installation
:link: /install/index
:link-type: doc
Install Kotori from a distribution package, container image, or PyPI and set up
the foundation services.
:::

:::{grid-item-card} Basic example with MQTT
:link: /start/basic-mqtt
:link-type: doc
Configure an MQTT application, publish a telemetry packet, and inspect the
automatically created Grafana dashboard.
:::

:::{grid-item-card} Basic example with HTTP
:link: /start/basic-http
:link-type: doc
Configure an HTTP application and submit the same telemetry packet over HTTP.
:::

:::{grid-item-card} Single sawtooth signal
:link: /start/sawtooth
:link-type: doc
Publish a dynamic test signal from the command line without sensor hardware.
:::

:::{grid-item-card} Troubleshooting
:link: /start/troubleshooting
:link-type: doc
Resolve common issues when data does not appear in Grafana.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
basic-mqtt
basic-http
sawtooth
troubleshooting
```
