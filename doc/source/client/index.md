```{include} ../_resources.md
```

(client)=
(clients)=

# Clients

## Libraries

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} MQTT libraries
:link: /client/mqtt
:link-type: doc
MQTT client libraries for Python, MicroPython, C++/Arduino, and other
platforms.
:::

:::{grid-item-card} HTTP libraries
:link: /client/http
:link-type: doc
HTTP client libraries for Python, MicroPython, PHP, and JavaScript/TypeScript.
:::
::::

## Framework support

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Homie
:link: /client/homie
:link-type: doc
Publish telemetry data in JSON format from a Homie-based ESP8266 firmware.
:::

:::{grid-item-card} Tasmota
:link: /integration/tasmota
:link-type: doc
Receive telemetry from devices running the Tasmota firmware.
:::
::::

## Full examples

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Bash
:link: /client/bash
:link-type: doc
Transmit telemetry data from the command line using MQTT or HTTP.
:::

:::{grid-item-card} C++ (Arduino/ESP8266)
:link: /client/arduino-esp8266
:link-type: doc
Send JSON over MQTT over WiFi on Arduino Core for ESP8266.
:::

:::{grid-item-card} Python
:link: /client/python
:link-type: doc
Transmit telemetry data using Python with MQTT or HTTP.
:::

:::{grid-item-card} MicroPython
:link: /client/micropython
:link-type: doc
Transmit telemetry data from MicroPython devices using MQTT or HTTP.
:::

:::{grid-item-card} Lua (NodeMCU)
:link: /client/lua-nodemcu
:link-type: doc
Send JSON over MQTT over WiFi on Lua for NodeMCU.
:::

:::{grid-item-card} JavaScript/TypeScript
:link: /client/javascript
:link-type: doc
Use the Terkin Telemetry client library for JavaScript and TypeScript.
:::

:::{grid-item-card} PHP
:link: /client/php
:link-type: doc
Transmit telemetry data to Kotori over HTTP from PHP.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
mqtt
http
homie
../integration/tasmota
bash
arduino-esp8266
python
micropython
lua-nodemcu
javascript
php
```
