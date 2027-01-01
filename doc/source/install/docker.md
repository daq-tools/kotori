```{include} ../_resources.md
```

(setup-docker)=

# Run through Docker

## Preface

This part of the documentation covers the installation of Kotori and the whole
software stack for telemetry data acquisition, processing and visualization on
systems running Docker.

The first step to using any software package is getting it properly installed.
Please read this section carefully.

After successfully installing the software, you might want to follow up with
its configuration at {ref}`getting-started`.

## Introduction

This section outlines how to conveniently run Mosquitto, CrateDB, InfluxDB,
MongoDB, Grafana and Kotori using Docker.

The repository provides two files `docker-compose.yml` and `.env`. They
are needed to run the whole foundation infrastructure. On top of that, Kotori
will be run within another container bind-mounting the local `etc/`
directory in order to bring in the configuration files.

Kotori is available as an OCI container image `ghcr.io/daq-tools/kotori:latest`,
`docker.io/daqzilla/kotori:latest`, and `quay.io/daq-tools/kotori:latest`,
including all dependencies of the `kotori[full]` package group. The image is
published to GitHub Container Registry, Docker Hub, and Quay for `amd64` and
`arm64` platforms.

- <https://github.com/daq-tools/kotori/pkgs/container/kotori>
- <https://hub.docker.com/r/daqzilla/kotori>
- <https://quay.io/repository/daq-tools/kotori>

Nightly OCI images are built automatically from the `main` branch and published
with the `nightly` tag, for example `ghcr.io/daq-tools/kotori:nightly`. They
track the latest development state and do not update the `latest` tag, which
follows tagged releases. Use them for testing upcoming changes rather than
production deployments.

:::{note}
The image entrypoint is `kotori`, so arguments passed to `docker run` are
forwarded to the `kotori` CLI directly. To run a different command inside the
image, such as a shell for troubleshooting, override the entrypoint:

```
docker run --rm --interactive --tty \
    --entrypoint /bin/bash \
    ghcr.io/daq-tools/kotori:latest
```
:::

:::{note}
Firmware channels are not supported in the published OCI image because Git and
the required build tools are not installed.
:::

:::{note}
Please note that this Docker Compose configuration is primarily suited for
evaluation and development purposes. As it either disables authentication
or uses insecure authentication credentials for Mosquitto, CrateDB, InfluxDB,
and Grafana, it is not prepared for production setups.
:::

## Prerequisites

This will give you Mosquitto, CrateDB, InfluxDB, MongoDB, Grafana, an improved
Grafana map panel plugin, and a command alias for invoking Kotori.

In order to invoke the auxiliary services, run:

```
docker compose up
```

Install Panodata Map Panel plugin into Grafana instance:

```
docker exec --interactive kotori_grafana_1 \
    bash -c '
        grafana-cli --pluginUrl https://github.com/panodata/panodata-map-panel/releases/download/0.16.0/panodata-map-panel-0.16.0.zip \
            plugins install panodata-map-panel; \
        pkill grafana-server
    '
```

Create a command alias for invoking Kotori:

```
alias kotori="docker run \
    --volume=$(pwd)/etc:/etc/kotori \
    --publish=24642:24642 \
    --network kotori_default \
    -it --rm ghcr.io/daq-tools/kotori:latest"
```

Preflight checks:

```
kotori --version
```

## Testdrive

This is a basic test walkthrough, to check if data is correctly routed from the
telemetry message bus to the database.

### CrateDB

This example uses CrateDB as time series database.

Invoke Kotori:

```
kotori --config /etc/kotori/docker/docker-cratedb.ini
```

Publish single reading using MQTT:

```
export CHANNEL_TOPIC=sensorwan-cratedb/foo/bar/1/data.json
docker run \
    --network kotori_default \
    -it --rm eclipse-mosquitto \
    mosquitto_pub -d -h mosquitto -t $CHANNEL_TOPIC -m '{"temperature": 42.84, "humidity": 83.1}'
```

Check if reading has been stored in CrateDB:

```
docker run \
    --network kotori_default \
    -it --rm crate \
    crash --hosts cratedb -c 'SELECT * FROM sensorwan_cratedb_foo.bar_1_sensors;'
```

Go to Grafana and visit the dashboard just created:

```
open "http://localhost:3000/?orgId=1&search=open&query=sensorwan-cratedb"
```

### InfluxDB

This example uses InfluxDB as time series database.

Invoke Kotori:

```
kotori --config /etc/kotori/docker/docker-influxdb.ini
```

Publish single reading using MQTT:

```
export CHANNEL_TOPIC=sensorwan-influxdb/foo/bar/1/data.json
docker run \
    --network kotori_default \
    -it --rm eclipse-mosquitto \
    mosquitto_pub -d -h mosquitto -t $CHANNEL_TOPIC -m '{"temperature": 42.84, "humidity": 83.1}'
```

Check if reading has been stored in InfluxDB:

```
docker run \
    --network kotori_default \
    -it --rm influxdb:1.8 \
    influx -precision=rfc3339 -host=influxdb -database=sensorwan_influxdb_foo -execute='SELECT * FROM bar_1_sensors'
```

Go to Grafana and visit the dashboard just created:

```
open "http://localhost:3000/?orgId=1&search=open&query=sensorwan-influxdb"
```
