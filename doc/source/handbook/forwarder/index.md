```{include} ../../_resources.md
```

(protocol-forwarders)=

# Channel forwarders

Channel forwarder applications have an important role inside the modular
Kotori toolkit.

They can be used for data acquisition through POST/PUT requests to defined HTTP
endpoints, data querying and export through GET requests, and will be the
foundation for generic UDP acquisition and for emitting telemetry data to the
WAMP bus.

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} HTTP acquisition API
:link: /handbook/forwarder/http-api-acquire
:link-type: doc
Configure an HTTP endpoint that forwards acquired data to MQTT.
:::

:::{grid-item-card} HTTP export API
:link: /handbook/forwarder/http-api-export
:link-type: doc
Configure an HTTP endpoint that exports data from a database.
:::
::::

:::{todo}
- mqtt-to-wamp
- udp-to-mqtt
- beradio-tcp-to-mqtt
:::

```{toctree}
:maxdepth: 1
:hidden:
http-api-acquire
http-api-export
```
