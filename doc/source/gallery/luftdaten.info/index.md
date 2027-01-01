```{include} ../../_resources.md
```

(vendor-luftdaten-info)=

# luftdaten.info

:::{attention}
While this endeavor was initially conceived in March 2017, it has
spawned a project on its own in the meanwhile.
It is called [Luftdatenpumpe] these days and will assist you in acquiring
air quality information from [luftdaten.info] (LDI) and from the
[Belgian Interregional Environment Agency (IRCEL - CELINE)] (IRCELINE).

The new project is now living at <https://github.com/panodata/luftdatenpumpe>.
:::

______________________________________________________________________

## About luftdaten.info

[luftdaten.info] is a community project from Stuttgart, Germany.
Due to its geographical location, they have high particulate matter (PM) levels on a regular basis.

People around the [OK Lab Stuttgart], a project supported by [code for germany]
of the [open knowledge foundation] constructed cost-effective particulate sensors easily to rebuild by everyone.
The sensor readings are acquired by the backend application [feinstaub-api], displayed in [luftdaten.info map]
and archived at [luftdaten.info Archive].

Luftdaten.info is in the process of installing low cost, crowdfunded sensor nodes across
many cities in Germany to measure PM levels.

## About Luftdatenpumpe

### Goal

The goal is to display data from luftdaten.info using a [Grafana] dashboard for data visualization.
Historical data should be able to be displayed by geographical location to make it a meaningful supplement
to the [luftdaten.info map] with more flexible access capabilities compared to the current
[RRDTOOL-based graphing](https://www.madavi.de/sensor/graph.php).
luftdaten.info already makes all historical data accessible on the [luftdaten.info Archive] (CSV format)
and live data via [luftdaten.info API] (JSON format).

There are two different data paths:

- [x] Read data from live json api and republish to MQTT, see {ref}`daq-mqtt`.
- [o] Import historical CSV data, see {ref}`CSV data acquisition <daq-http-csv>`.

### Description

The main workhorse, [luftdatenpumpe] requests data from the live API of luftdaten.info each 10 minutes,
enriches it with geographic location information (reverse geocoding) and republishes its results to the MQTT bus.
Kotori picks it up from there, stores it into InfluxDB with appropriate tags as pivot points and
adds a corresponding [Grafana] dashboard for data visualization.

As one of the authors of the [feinstaub-api]
outlined [here](https://github.com/opendata-stuttgart/sensors-software/issues/33#issuecomment-272711445):

> You can easily implement a "proxy" that translates json to mqtt. Then you can use this proxy as a custom api.
>
> Historical data can be found here: 
>
> <https://archive.luftdaten.info/>
>
> Graphs can be found here: 
>
> <https://www.madavi.de/sensor/graph.php>
>
> Live data can be found here: 
>
> <https://api.luftdaten.info/static/v1/data.json>
>
> This file is updated every minute and contains all sensors and values sent to the server in the last 5 minutes.

[luftdatenpumpe] is such a translator and can be used as an universal MQTT forwarder.

## Demo

### Live Data

- [Feinstaub Verlauf Berlin](https://luftdaten.hiveeyes.org/grafana/d/bEe6HJamk/feinstaub-verlauf-berlin)
- [Feinstaub Karte Deutschland](https://luftdaten.hiveeyes.org/grafana/d/000000004/feinstaub-karte-deutschland)

### List of stations

- [LDI Stations #1 » Select by name, country and state](https://weather.hiveeyes.org/grafana/d/yDbjQ7Piz/amo-ldi-stations-1-select-by-name-country-and-state)
- [LDI Stations #2 » Cascaded » Stations](https://weather.hiveeyes.org/grafana/d/Oztw1OEmz/amo-ldi-stations-2-cascaded-stations)
- [LDI Stations #3 » Cascaded » Measurements](https://weather.hiveeyes.org/grafana/d/lT4lLcEiz/amo-ldi-stations-3-cascaded-measurements)
- [LDI Stations #4 » Select by sensor type](https://weather.hiveeyes.org/grafana/d/kMIweoPik/amo-ldi-stations-4-select-by-sensor-type)

## Screenshots and live data

### Live data

```{raw} html
<iframe src="https://luftdaten.hiveeyes.org/grafana/d-solo/bEe6HJamk/feinstaub-verlauf-berlin?theme=light&var-location_id=1071&panelId=18" width="100%" height="600" frameborder="0"></iframe>
```

### Screenshots

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-by-location.jpg
:alt: luftdaten.info - Measurement timeseries by location, with EU-Limits as threshold
:  lines
:target: https://luftdaten.hiveeyes.org/grafana/particulates-trend
:width: 1024

luftdaten.info - Measurement timeseries by location, with EU-Limits as threshold lines
:::

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-current-gauge-green.jpg
:alt: luftdaten.info - Current measurement value, with EU-Limits (green)
:target: https://luftdaten.hiveeyes.org/grafana/particulates-trend
:width: 1024

luftdaten.info - Current measurement value, with EU-Limits (green)
:::

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-current-gauge-orange.jpg
:alt: luftdaten.info - Current measurement value, with EU-Limits (orange)
:target: https://luftdaten.hiveeyes.org/grafana/particulates-trend
:width: 1024

luftdaten.info - Current measurement value, with EU-Limits (orange)
:::

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-location-chooser.jpg
:alt: luftdaten.info - Location chooser
:width: 480

luftdaten.info - Location chooser
:::

:::{figure} https://ptrace.getkotori.org/2017-05-05_luftdaten-grafana-worldmap.jpg
:alt: luftdaten.info - Grafana Worldmap
:target: https://luftdaten.hiveeyes.org/grafana/particulates-map
:width: 1024

luftdaten.info - Grafana Worldmap
:::

(luftdaten-info-setup)=

## Setup

This section is about running the whole platform on your own hardware.
For full installation of the [InfluxDB]/[Grafana]/[Mosquitto]/[Kotori] stack, please have a look at the {ref}`kotori-setup` page.

### InfluxDB

Configure `/etc/influxdb/influxdb.conf`:

```
[[udp]]
  # High-traffic UDP
  enabled = true
  bind-address = ":4445" # the bind address
  database = "luftdaten_testdrive" # Name of the database that will be written to
  batch-size = 5000 # will flush if this many points get buffered
  batch-timeout = "30s" # will flush at least this often even if the batch-size is not reached
  batch-pending = 100 # number of batches that may be pending in memory
  read-buffer = 8388608 # (8*1024*1024) UDP read buffer size
```

Then:

```
systemctl restart influxdb
```

### Kotori

Activate [luftdaten.ini](https://github.com/daq-tools/kotori/blob/main/etc/examples/vendors/luftdaten.ini) as configuration:

```
ln -sr /etc/kotori/examples/vendors/luftdaten.ini /etc/kotori/apps-available/
ln -sr /etc/kotori/apps-available/luftdaten.ini /etc/kotori/apps-enabled/
systemctl restart kotori
```

### Luftdatenpumpe

[luftdatenpumpe] requests data from the live API of luftdaten.info,
enriches it with geospatial information and republishes it to the MQTT bus.

#### Synopsis

```
/opt/kotori/bin/luftdatenpumpe --mqtt-uri mqtt://mqtt.example.org/luftdaten/testdrive/earth/42/data.json --geohash --reverse-geocode --progress
2017-04-22 03:55:50,426 [kotori.vendor.luftdaten.luftdatenpumpe] INFO   : Publishing data to MQTT URI mqtt://mqtt.example.org/luftdaten/testdrive/earth/42/data.json
2017-04-22 03:55:51,396 [kotori.vendor.luftdaten.luftdatenpumpe] INFO   : Timestamp of first record: 2017-04-22T01:50:02Z
100%|..........................................................................| 6782/6782 [01:01<00:00, 109.77it/s]
```

#### Run each 10 minutes

`/etc/cron.d/luftdatenpumpe`:

```
# /etc/cron.d/luftdatenpumpe -- forward data from luftdaten.info json api to mqtt

# run luftdatenpumpe each 10 minutes
*/10 * * * * root /opt/kotori/bin/luftdatenpumpe --mqtt-uri mqtt://mqtt.example.org/luftdaten/testdrive/earth/42/data.json --geohash --reverse-geocode --progress
```

## Usage

This is an ad hoc example about how to republish measurement data.

Subscribe to the luftdaten.info feed on MQTT:

```
mosquitto_sub -h mqtt.example.org -t 'luftdaten/#' -v
```

Start feeding measurements:

```
luftdatenpumpe --mqtt-uri mqtt://mqtt.example.org/luftdaten/testdrive/earth/42/data.json --geohash --reverse-geocode --progress
```

Data payloads will be per-sensor in JSON format, enriched by geographic location information.

Example MQTT messages:

```
luftdaten/testdrive/earth/42/data.json {"sensor_id": 2115, "sensor_type": "SDS011", "P1": 11.17, "P2": 7.95,               "time": "2017-05-05T01:27:42Z", "location_id": 1064, "geohash": "u33dbz90yu6r", "location_name": "Gr\u00fcntaler Stra\u00dfe, Gesundbrunnen, Berlin, DE"}
luftdaten/testdrive/earth/42/data.json {"sensor_id": 2116, "sensor_type": "DHT22",  "temperature": 12.3, "humidity": 65.5, "time": "2017-05-05T01:27:42Z", "location_id": 1064, "geohash": "u33dbz90yu6r", "location_name": "Gr\u00fcntaler Stra\u00dfe, Gesundbrunnen, Berlin, DE"}
```

## Credits

- All the people of luftdaten.info.
- Richard Pobering for thoughtful design decisions, hard work on the beautiful Grafana dashboards and for pushing things forward in general.

## Agenda

:::{todo}
Import **historical data** from the [luftdaten.info Archive].

All acquisition infrastructure for reading the {ref}`daq-http-csv` is in place already,
but there is still some data munging required. To get results of similar richness as the live data import,
some parts of the code should be refactored from the [luftdatenpumpe] program to the internal data
acquisition routines to provide things like reverse geocoding also when importing raw CSV files.
:::

:::{todo}
There are more things on the {ref}`todo list <luftdaten-info-todo>`.
:::

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Luftdatenpumpe v0 Agenda
:link: /gallery/luftdaten.info/agenda
:link-type: doc
Planned work for historical data imports and related features.
:::

:::{grid-item-card} Luftdatenpumpe v0 Backlog
:link: /gallery/luftdaten.info/backlog
:link-type: doc
Open tasks and follow-up items.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
agenda
backlog
```

[code for germany]: https://codefor.de/
[feinstaub-api]: https://github.com/opendata-stuttgart/feinstaub-api
[luftdaten.info api]: https://api.luftdaten.info/static/v1/data.json
[luftdaten.info archive]: http://archive.luftdaten.info
[luftdaten.info map]: http://deutschland.maps.luftdaten.info/
[ok lab stuttgart]: https://codefor.de/stuttgart/
[open knowledge foundation]: https://okfn.de/
[source - theguardian.com 2017]: https://www.theguardian.com/cities/2017/mar/02/stuttgart-residents-sue-mayor-bodily-harm-air-pollution
