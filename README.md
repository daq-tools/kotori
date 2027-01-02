# Kotori DAQ

<div align="center">

<a href=".">
  <!-- Both variants carry a matching background plate, so the artwork stays
       legible if a renderer selects the variant opposite to its page theme. -->
  <picture>
    <source srcset="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/chart-recorder-dark.webp" media="(prefers-color-scheme: dark)" type="image/webp" />
    <source srcset="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/chart-recorder.webp" media="(prefers-color-scheme: light)" type="image/webp" />
    <img src="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/chart-recorder.webp" alt="Chart recorder" width="256" class="chart-recorder" />
  </picture>
</a>

*Telemetry data acquisition and sensor networks for humans.*

[![Open Knowledge Foundation](https://assets.okfn.org/images/ok_buttons/oc_80x15_blue.png)](https://okfn.org/opendata/)
[![Open Knowledge Foundation](https://assets.okfn.org/images/ok_buttons/ok_80x15_red_green.png)](https://okfn.org/opendata/)
[![Open Knowledge Foundation](https://assets.okfn.org/images/ok_buttons/os_80x15_orange_grey.png)](https://okfn.org/opendata/)

</div>

---

**Status:**

[![Project status (alpha, beta, stable)](https://img.shields.io/pypi/status/kotori.svg)](https://pypi.org/project/kotori/)
[![CI outcome](https://github.com/daq-tools/kotori/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/daq-tools/kotori/actions/workflows/tests.yml)
[![Code coverage](https://codecov.io/gh/daq-tools/kotori/branch/main/graph/badge.svg)](https://codecov.io/gh/daq-tools/kotori)
[![Package version on PyPI](https://img.shields.io/pypi/v/kotori.svg)](https://pypi.org/project/kotori/)
[![Project license](https://img.shields.io/pypi/l/kotori.svg)](https://pypi.org/project/kotori/)

**Usage:**

[![PyPI downloads](https://static.pepy.tech/personalized-badge/kotori?period=total&left_text=PyPI%20downloads&left_color=gray&right_color=orange)](https://pepy.tech/project/kotori)
[![Docker Hub image downloads](https://img.shields.io/docker/pulls/daqzilla/kotori.svg?label=docker.io%20downloads&logo=docker&color=2496ed)](https://hub.docker.com/r/daqzilla/kotori)
[![GHCR image downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fghcr-badge.elias.eu.org%2Fapi%2Fdaq-tools%2Fkotori%2Fkotori&query=downloadCount&label=ghcr.io%20downloads&color=2496ed&logo=github)](https://github.com/daq-tools/kotori/pkgs/container/kotori)
[![Quay.io image](https://img.shields.io/badge/quay.io-daq--tools%2Fkotori-2496ed?logo=redhat&logoColor=white)](https://quay.io/repository/daq-tools/kotori)

**Compatibility:**

[![Supported Mosquitto versions](https://img.shields.io/badge/Mosquitto-1.5%2C%201.6%2C%202.x-blue.svg)](https://github.com/eclipse/mosquitto)
[![Supported Grafana versions](https://img.shields.io/badge/Grafana-5.x%20--%2013.x-blue.svg)](https://github.com/grafana/grafana)
[![Supported CrateDB versions](https://img.shields.io/badge/CrateDB-4.2%20--%205.x-blue.svg)](https://github.com/crate/crate)
[![Supported InfluxDB versions](https://img.shields.io/badge/InfluxDB-1.6%2C%201.7%2C%201.8-blue.svg)](https://github.com/influxdata/influxdb)
[![Supported MongoDB versions](https://img.shields.io/badge/MongoDB-3.x%20--%209.x-blue.svg)](https://github.com/mongodb/mongo)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/kotori.svg)](https://pypi.org/project/kotori/)

---

## About

Kotori is a multi-channel, multi-protocol telemetry data acquisition and graphing
toolkit for [time series] data processing also known as [data historian].

It supports a variety of scenarios in scientific environmental monitoring projects,
for building and operating distributed sensor networks, and for industrial data
acquisition applications.

### Details

Kotori is a data and protocol broker within [SCADA] / [MDE]
systems, exclusively built upon industry-grade [free and open-source software]
like [Grafana], [Mosquitto], [CrateDB], or [InfluxDB]. It is written in [Python],
and uses the [Twisted] networking library.

The best way to find out what you can do with Kotori, is by looking at
some outlined [scenarios] and by reading how others are using it at the
[example gallery][gallery]. To learn more about the technical details, have
a look at the used [technologies].

### Features

- Multi-channel and multi-protocol data-acquisition and -storage. Collect and
  store sensor data from different kinds of devices, data sources, and protocols.
- Built-in sensor adapters, flexible configuration capabilities, durable
  database storage and unattended graph visualization.
- Based on an infrastructure toolkit assembled from different components
  suitable for data-acquisition, -storage, -fusion, -graphing and more.
- Leverage the flexible data acquisition integration framework for building
  telemetry data acquisition and logging systems, test benches, or sensor
  networks for environmental monitoring systems, as well as other kinds of
  data-gathering and -aggregation projects.
- It integrates well with established hardware-, software- and
  data acquisition workflows through flexible adapter interfaces.

## Installation

Kotori can be installed in different ways, see [all installation options].
You may prefer using a Debian package, install it from the Python Package
Index (PyPI), or run it within a development environment directly from the
Git repository, see [sandbox installation instructions].

## Synopsis

A compact example how to submit measurement data on a specific channel, using
MQTT and HTTP, and export it again.

### Data acquisition

First, let's define a data acquisition channel:

```
CHANNEL=amazonas/ecuador/cuyabeno/1
```

and some example measurement data:

```
DATA='{"temperature": 42.84, "humidity": 83.1}'
```

Submit with MQTT:

```
MQTT_BROKER=daq.example.org
echo "$DATA" | mosquitto_pub -h $MQTT_BROKER -t $CHANNEL/data.json -l
```

Submit with HTTP:

```
HTTP_URI=https://daq.example.org/api/
echo "$DATA" | curl --request POST --header 'Content-Type: application/json' --data @- $HTTP_URI/$CHANNEL/data
```

### Data export

Measurement data can be exported in a variety of formats.

This is a straight-forward example for CSV data export:

```
http $HTTP_URI/$CHANNEL/data.csv
```

## Acknowledgements

Thanks a stack to all the [contributors] who helped to co-create and conceive
Kotori in one way or another. You know who you are.

## Project information

### Contributions

Every kind of contribution, feedback, or patch, is much welcome. [Create an
issue][create an issue] or submit a patch if you think we should include a new feature, or to
report or fix a bug.

### Development

In order to setup a development environment on your workstation, please head over
to the [development sandbox] documentation. When you see the software tests succeed,
you should be ready to start hacking.

### Resources

- [Source code](https://github.com/daq-tools/kotori)
- [Documentation](https://getkotori.org/)
- [Python Package Index (PyPI)](https://pypi.org/project/kotori/)

### License

The project is licensed under the terms of the GNU AGPL license, see [LICENSE].

## Supported by

<a href="https://jb.gg/OpenSourceSupport">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/jetbrains-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/jetbrains.svg">
    <img src="https://raw.githubusercontent.com/daq-tools/kotori/main/doc/source/_static/img/jetbrains.svg" alt="JetBrains" class="jetbrains-logo">
  </picture>
</a>

Special thanks to the people at JetBrains s.r.o. for supporting us with
excellent development tooling.

[all installation options]: https://kotori.readthedocs.io/install/
[autobahn]: https://crossbar.io/autobahn/
[contributors]: https://kotori.readthedocs.io/project/contributors.html
[cratedb]: https://github.com/crate/crate
[create an issue]: https://github.com/daq-tools/kotori/issues/new
[data historian]: https://en.wikipedia.org/wiki/Operational_historian
[development sandbox]: https://kotori.readthedocs.io/development/sandbox.html
[free and open-source software]: https://en.wikipedia.org/wiki/Free_and_open-source_software
[gallery]: https://kotori.readthedocs.io/gallery/index.html
[grafana]: https://en.wikipedia.org/wiki/Grafana
[influxdb]: https://en.wikipedia.org/wiki/InfluxDB
[license]: https://github.com/daq-tools/kotori/blob/main/LICENSE
[mde]: https://de.wikipedia.org/wiki/Maschinendatenerfassung
[mongodb]: https://en.wikipedia.org/wiki/MongoDB
[mosquitto]: https://github.com/eclipse/mosquitto
[mqtt]: https://en.wikipedia.org/wiki/MQTT
[python]: https://www.python.org/
[sandbox installation instructions]: https://kotori.readthedocs.io/development/sandbox.html
[scada]: https://en.wikipedia.org/wiki/SCADA
[scenarios]: https://kotori.readthedocs.io/about/scenario.html
[technologies]: https://kotori.readthedocs.io/about/technology.html
[time series]: https://en.wikipedia.org/wiki/Time_series
[twisted]: https://en.wikipedia.org/wiki/Twisted_(software)
