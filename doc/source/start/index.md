```{include} ../_resources.md
```

(start)=
(getting-started)=

# Get started

New to Kotori? Use these guides to install Kotori, run a basic data acquisition
session, and get help when data does not appear as expected.

- {ref}`Installation <kotori-setup>` explains how to install Kotori from a
  distribution package, container image, or PyPI and how to set up the
  foundation services.

- {ref}`Basic example with MQTT <basic-mqtt-example>` walks through configuring
  an MQTT application, publishing a telemetry packet, and inspecting the
  automatically created Grafana dashboard.

- {ref}`Basic example with HTTP <basic-http-example>` shows how to configure an
  HTTP application and submit the same telemetry packet over HTTP.

- {ref}`Single sawtooth signal <sawtooth-signal>` describes how to publish a
  dynamic test signal from the command line without sensor hardware.

- {ref}`Troubleshooting <kotori-troubleshooting>` lists common issues and
  solutions when data does not appear in Grafana.

```{toctree}
:maxdepth: 1
:hidden:
basic-mqtt
basic-http
sawtooth
troubleshooting
```
