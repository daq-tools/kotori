(integrations)=
(kotori-decoders)=
# Integrations

Integration adapter and decoder components will know about device- or platform-
specific payload formats, and will decode telemetry messages appropriately and
mostly transparently.

This documentation section enumerates the collection of integrations shipped
with Kotori. Adding more integrations is possible.


```{toctree}
:caption: Protocols
:maxdepth: 1
:hidden:

../handbook/acquisition/protocol/mqtt
../handbook/acquisition/protocol/http
```

```{toctree}
:caption: Conventions
:maxdepth: 1
:hidden:

SensorWAN <sensorwan/index>
```

```{toctree}
:caption: Device/vendor integrations
:maxdepth: 1
:hidden:

airrohr
foshk
tasmota
tts-ttn
```


## Protocols

::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: daq-mqtt
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### MQTT

Measurement readings can be acquired through MQTT, using JSON, or other payload formats.

<small>
<strong>Categories:</strong> generic, baseline, networking
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`eth` {bdg-primary-line}`wifi` {bdg-primary-line}`mqtt`

{bdg-success-line}`ANY`

{bdg-secondary-line}`ANY`
:::
::::
:::::

::::::


::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: daq-http
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### HTTP

Measurement readings can be acquired through HTTP, using JSON, CSV, or other payload formats.

<small>
<strong>Categories:</strong> generic, baseline, networking
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`eth` {bdg-primary-line}`wifi` {bdg-primary-line}`http`

{bdg-success-line}`ANY`

{bdg-secondary-line}`ANY`
:::
::::
:::::

::::::


## Conventions

::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: sensorwan
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
### SensorWAN

The SensorWAN channel addressing scheme can be used for assigning telemetry
data communication channels to individual sensor nodes in wide-area sensor
network scenarios, or similar multi-node, multi-sensor environments.

It can handle addressing individual devices and channel bundles in
a natural way, enabling both direct and trunking communications.

<small>
<strong>Categories:</strong> polyglot, multi-sensor, multi-device, open source specification
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`network` {bdg-primary-line}`bus:any` {bdg-primary-line}`request-response:any`

{bdg-success-line}`MANY`

{bdg-secondary-line}`MANY`
:::
::::
:::::

::::::


## Vendors

::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: integration-airrohr
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### Airrohr

Receive and record telemetry data from air particulate measurement devices of the
Sensor.Community (formerly Luftdaten.Info) project, running the Airrohr Firmware.

<small>
<strong>Categories:</strong> environmental monitoring, citizen science, multi-sensor,
global sensor network
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`wifi` {bdg-primary-line}`http` {bdg-primary-line}`influxdb` {bdg-primary-line}`csv` {bdg-primary-line}`json`

{bdg-success-line}`SPS30` {bdg-success-line}`SDS011` {bdg-success-line}`BMP180` {bdg-success-line}`BMP/E 280` {bdg-success-line}`NEO-6M` {bdg-success-line}`DHT22`

{bdg-secondary-line}`esp8266`
:::
::::
:::::

::::::


::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: integration-foshk
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### Fine Offset (FOSHK)

Receive and record telemetry data over HTTP from weather stations and gateways
manufactured by Fine Offset (FOSHK), including white-label products by
[Ambient Weather](https://ambientweather.com/),
[Ecowitt](https://www.ecowitt.com/), and
[Froggit](https://www.froggit.de/).

<small>
<strong>Categories:</strong> environmental monitoring, weather station,
multi-sensor, vendor
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`wifi` {bdg-primary-line}`http` {bdg-primary-line}`form-urlencoded`

{bdg-success-line}`MANY`

{bdg-secondary-line}`MANY`
:::
::::
:::::

::::::


::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: integration-tasmota
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### Tasmota

Receive and record telemetry data over MQTT, from devices running the Tasmota firmware.

<small>
<strong>Categories:</strong> polyglot, multi-sensor, multi-device, open source framework
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`wifi` {bdg-primary-line}`mqtt` {bdg-primary-line}`json`

{bdg-success-line}`MANY`

{bdg-secondary-line}`esp8266` {bdg-secondary-line}`esp32`
:::
::::
:::::

::::::


::::::{grid} 1
:margin: 0
:padding: 0

:::::{grid-item-card}
:link: integration-tts-ttn
:link-type: ref
::::{grid} 2
:margin: 0
:padding: 0

:::{grid-item}
:columns: 8
#### The Things Stack & Network (TTS, TTN)

Receive and decode telemetry data from devices on the LoRaWAN network controller
implementation The Things Stack (TTS) / The Things Network (TTN), using HTTP
webhooks, and store it into timeseries databases for near real-time querying.

<small>
<strong>Categories:</strong> polyglot, multi-sensor, multi-device, LoRaWAN
</small>
:::
:::{grid-item}
:columns: 4
{bdg-primary-line}`rf/ism` {bdg-primary-line}`lorawan` {bdg-primary-line}`json`

{bdg-success-line}`MANY`

{bdg-secondary-line}`MANY`
:::
::::
:::::

::::::
