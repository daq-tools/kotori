```{include} ../_resources.md
```

(weewx-mqtt-faq)=

# Ingesting weather data from WeeWX using MQTT

## Introduction

I'm writing a thesis about automatic acquisition of meteorological
data from the Davis Vantage Pro2 station and i'm using [Kotori] and [WeeWX] for that,
based on {ref}`Kotori's WeeWX integration <vendor-weewx>`.
I have a question about how [Kotori] ingests data to [InfluxDB].
Is it through HTTP GET requests? What does Kotori do to the JSON that comes from MQTT?

- Firstly, I utilized the [MQTT Plugin for WeeWX] to publish data to the MQTT broker with a specific topic.
- Then, I subscribed [Kotori] to that topic by specifying it in the configuration file `weewx.ini`.
- By subscribing to that topic, I now have the JSON payload and now I want to ingest that data into
  [InfluxDB] accordingly. I don't want to publish again data into the broker like outlined within
  [MQTT data acquisition](https://getkotori.org/docs/handbook/acquisition/protocol/mqtt.html).

(weewx-field-reference)=

## Field reference

WeeWX already adapts station hardware and calculates derived observations.
Kotori ingests the JSON loop packets it publishes over MQTT as-is, so a separate
station decoder is not required.

WeeWX field names combine an observation name with a unit suffix added by the
MQTT plugin, for example `outTemp_C`, `windSpeed_kph`, or `pressure_mbar`.
`usUnits` identifies the WeeWX unit system (`1` = US customary, `16` = METRIC,
`17` = METRICWX), and `dateTime` is the observation time as Unix epoch seconds.

Most observation names are self-explanatory or documented by WeeWX. The
following table explains fields that are less obvious, or specific to Davis
Vantage stations.

:::{list-table} Selected WeeWX / Davis Vantage fields
:widths: 35 65
:header-rows: 1
:class: table-generous

* - Field
  - Description
* - `usUnits`
  - Unit system code: `1` = US customary, `16` = METRIC, `17` = METRICWX.
* - `dateTime`
  - Observation time as Unix epoch seconds.
* - `interval_minute`
  - Archive/reporting interval in minutes.
* - `barometer_mbar`, `pressure_mbar`, `altimeter_mbar`
  - `barometer` is pressure reduced to sea level, `pressure` is raw station
    pressure at console altitude, and `altimeter` is the altimeter setting based
    on the standard atmosphere.
* - `outTemp_C`, `inTemp_C`, `outHumidity`, `inHumidity`
  - Outside/inside temperature and relative humidity.
* - `dewpoint_C`, `inDewpoint`, `windchill_C`, `heatindex_C`, `appTemp_C`, `humidex_C`
  - Calculated thermal comfort values: dew point, wind chill, heat index,
    apparent temperature, and humidex.
* - `windSpeed_kph`, `windSpeed10_kph`, `windGust_kph`
  - Current wind speed, 10-minute average wind speed, and wind gust speed.
* - `windDir`, `windGustDir`
  - Wind and gust direction in degrees.
* - `windrun_km`
  - Wind run: the distance traveled by air passing the station since midnight.
* - `cloudbase_meter`
  - Estimated cloud base altitude.
* - `rain_cm`, `rainRate_cm_per_hour`
  - Rain since the previous packet and current rain rate.
* - `hourRain_cm`, `dayRain_cm`, `rain24_cm`, `monthRain_cm`, `yearRain_cm`, `stormRain_cm`
  - Rainfall accumulators for the hour, day, 24 hours, month, year, and current
    storm event.
* - `stormStart`
  - Unix timestamp when the current storm/rain event started.
* - `ET_cm`, `dayET`, `monthET`, `yearET`
  - Evapotranspiration (ET) for the current record, day, month, and year.
* - `radiation_Wpm2`, `UV`
  - Solar radiation in W/m² and UV index.
* - `highRadiation`, `highUV`, `highOutTemp`, `lowOutTemp`
  - High/low values recorded during the current archive period.
* - `leafTemp1_C`, `leafWet4`, `watertemp`
  - Leaf temperature, leaf wetness count (0 = dry, 15 = wet), and water
    temperature.
* - `consBatteryVoltage_volt`, `txBatteryStatus`
  - Console battery voltage and transmitter battery status bitfield (`0` means
    no transmitter battery alarm is active).
* - `rxCheckPercent`
  - Reception quality: percentage of expected radio packets received.
* - `forecastIcon`
  - Encoded Davis forecast icon bitfield. Examples: `8` = mostly clear/sunny,
    `6` = partly cloudy, `2` = mostly cloudy, `3` = rain within 12 hours,
    `18` = snow within 12 hours.
* - `forecastRule`
  - Davis forecast rule number used to select the console's forecast message.
* - `trendIcon`
  - Barometer trend indicator reported by the station driver.
* - `sunrise`, `sunset`
  - Unix timestamps for sunrise and sunset.
* - `insideAlarm`, `rainAlarm`, `outsideAlarm1`, `outsideAlarm2`, `extraAlarm1`–`extraAlarm8`, `soilLeafAlarm1`–`soilLeafAlarm4`
  - Bitfields for currently active console alarms. `0` means no alarm is active;
    set bits identify triggered alarm thresholds.
:::

______________________________________________________________________

## Data ingest using MQTT

### Question

Are you sure the data is ingested into InfluxDB through MQTT without using HTTP POST requests?

### Answer

You are on the right path, that is exactly how it works. By publishing measurement data to the
[MQTT] bus and configuring [Kotori] appropriately, it will converge the data into the [InfluxDB]
timeseries database without further ado.
Using HTTP POST is a different path for ingesting data, we will just use MQTT here.

______________________________________________________________________

## Application configuration

```{highlight} ini
```

### Question

What does this `application` option in the configuration snippet mean?

```
; -----------------------------
; Data acquisition through MQTT
; -----------------------------
[weewx]
enable      = true
type        = application
realm       = weewx
mqtt_topics = weewx/#
application = kotori.daq.application.mqttkit:mqttkit_application
```

### Answer

The core of each data acquisition application is its configuration object.
`application` designates the machinery should invoke the entrypoint function
`mqttkit_application` within the Python module `kotori.daq.application.mqttkit`
for spawing an application.

For further details, see also
[mqttkit_application](https://github.com/daq-tools/kotori/blob/0.24.5/kotori/daq/application/mqttkit.py#L38-L40)
and the documentation section about the {ref}`faq-application-object`.

______________________________________________________________________

(weewx-export)=

## Exporting data

```{highlight} ini
```

### Question

I have a question about the export of data from [InfluxDB] in the `weewx.ini`
configuration file. My question is about the `source`, `target` and
`transform` options within the configuration snippet referenced below.

- The `source` option defines a HTTP GET request to the database.
- The `target` option is used to define the [InfluxDB] database and
  measurement where the timeseries data is stored.
- Maybe you can shed some more light onto the `transform` option.
- Is this snippet used to get the JSON payload published in order to put it into InfluxDB?
- Why is the export necessary if I can see data in Grafana already?

```
; ----------------------------------------------------------------------
; Data export
; https://getkotori.org/docs/handbook/export/
; https://getkotori.org/docs/handbook/forwarders/http-api-export.html
; ----------------------------------------------------------------------
[weewx.data-export]
enable          = true

type            = application
application     = kotori.io.protocol.forwarder:boot

realm           = weewx
source          = http:/api/{realm:weewx}/{network:.*}/{gateway:.*}/{node:.*}/{slot:(data|event)}.{suffix} [GET]
target          = influxdb:/{database}?measurement={measurement}
transform       = kotori.daq.strategy.wan:WanBusStrategy.topology_to_storage,
                  kotori.io.protocol.influx:QueryTransformer.transform
```

### Answer

> Is this snippet used to get the JSON payload published in order to put it into InfluxDB?

It is rather about "retreiving" the data from InfluxDB. This snippet implements the **data export functionality**.

> Maybe you can shed some more light onto the `transform` option.

This is how you read this configuration snippet:

> The `source` option defines a HTTP GET endpoint which, when requested,
> will run an InfluxDB query against the thing defined by `target` after being
> transformed through the machinery defined by `transform`.

All the heavy lifting is under the hood and implemented by the designated
software components like [WanBusStrategy] and QueryTransformer. The
configuration object just ties things together.

The `transform` setting is for defining components which take the request
data and build a sensible InfluxDB query and appropriate request from it in
order to pull data from InfluxDB.

## Conclusion

We hope this will shed more light onto the whole thing how data is flowing
from [WeeWX] over [MQTT] through the [Kotori] into [InfluxDB] and how it is
finally displayed within [Grafana].

All of these mechanisms and subsystems have been designed to a) get you
started with data acquisition and graphing instantly and b) will give
you the freedom to establish any number of data acquisition channels
without having to provision them explicitly beforehand.
The motto here is: Just throw a bunch of JSON at the system.

Feel free to ask for more specific things which might still be unclear.

## Resources

- <https://community.hiveeyes.org/t/messdaten-an-die-hiveeyes-plattform-ubermitteln/1813>
- <https://community.hiveeyes.org/t/how-do-measurements-flow-from-mqtt-to-grafana/729>
- <https://github.com/daq-tools/kotori/issues/12>
- <https://github.com/daq-tools/kotori/issues/13>
- <https://weewx.com/docs/latest/hardware/vantage>
- <https://weewx.com/docs/latest/reference/units>
