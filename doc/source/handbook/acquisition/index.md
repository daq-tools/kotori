```{include} ../../_resources.md
```

(data-acquisition)=
(kotori-client-handbook)=

# Data acquisition

{ref}`Kotori` offers communication paths for data acquisition from different
kinds of sensor nodes.

## Protocols

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} MQTT
:link: /handbook/acquisition/protocol/mqtt
:link-type: doc
Acquire measurement readings over MQTT using JSON, CSV, NDJSON, and other
payload formats.
:::

:::{grid-item-card} HTTP
:link: /handbook/acquisition/protocol/http
:link-type: doc
Acquire measurement readings over HTTP using JSON, CSV, NDJSON, and other
payload formats.
:::

:::{grid-item-card} UDP
:link: /handbook/acquisition/protocol/udp
:link-type: doc
Receive telemetry messages over UDP.
:::
::::

## Events and metadata

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Events API
:link: /handbook/acquisition/event
:link-type: doc
Submit events and annotations over MQTT and HTTP.
:::

:::{grid-item-card} Timestamp formats
:link: /handbook/acquisition/timestamp
:link-type: doc
Accepted timestamp formats and how Kotori interprets them.
:::

:::{grid-item-card} MQTT error signalling
:link: /handbook/acquisition/error-signalling
:link-type: doc
Report errors and rejected messages through dedicated channels.
:::
::::

## Serialization formats

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Plain C structs
:link: /handbook/acquisition/format/struct
:link-type: doc
Decode binary payloads defined by C struct declarations.
:::

:::{grid-item-card} Bencode
:link: /handbook/acquisition/format/bencode
:link-type: doc
Decode Bencoded payloads.
:::
::::

## Examples

A {ref}`sawtooth-signal` is convenient to publish measurement values without
having any hardware in place.

```{toctree}
:maxdepth: 1
:hidden:
protocol/mqtt
protocol/http
protocol/udp
event
timestamp
error-signalling
format/struct
format/bencode
```
