```{include} ../_resources.md
```

(integrations)=
(kotori-decoders)=

# Integrations

Integration adapter and decoder components know about device- or
platform-specific payload formats, and decode telemetry messages appropriately
and mostly transparently.

This documentation section enumerates the collection of integrations shipped
with Kotori. Adding more integrations is possible.

## Protocols

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} MQTT
:link: /handbook/acquisition/protocol/mqtt
:link-type: doc
Measurement readings can be acquired through MQTT using JSON, or other payload
formats.
:::

:::{grid-item-card} HTTP
:link: /handbook/acquisition/protocol/http
:link-type: doc
Measurement readings can be acquired through HTTP using JSON, CSV, or other
payload formats.
:::
::::

## Conventions

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} SensorWAN
:link: /integration/sensorwan/index
:link-type: doc
The SensorWAN channel addressing scheme assigns telemetry data communication
channels to individual sensor nodes in wide-area sensor networks.
:::
::::

## Device and vendor integrations

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Airrohr
:link: /integration/airrohr
:link-type: doc
Receive telemetry from Sensor.Community particulate measurement devices running
the Airrohr firmware.
:::

:::{grid-item-card} Fine Offset (FOSHK)
:link: /integration/foshk
:link-type: doc
Receive telemetry over HTTP from Fine Offset weather stations and gateways,
including Ambient Weather, Ecowitt, and Froggit.
:::

:::{grid-item-card} Tasmota
:link: /integration/tasmota
:link-type: doc
Receive telemetry over MQTT from devices running the Tasmota firmware.
:::

:::{grid-item-card} The Things Stack & Network (TTS, TTN)
:link: /integration/tts-ttn
:link-type: doc
Decode LoRaWAN telemetry from The Things Stack and The Things Network using
HTTP webhooks.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
../handbook/acquisition/protocol/mqtt
../handbook/acquisition/protocol/http
sensorwan/index
airrohr
foshk
tasmota
tts-ttn
```
