```{include} ../_resources.md
```

(installation)=
(kotori-setup)=

# Installation

Kotori can be installed through a Debian package ¹², by using OCI container
images from GitHub Container Registry, Docker Hub, or Quay, from the Python
Package Index (PyPI), or from the Git repository.

For running Kotori in a full configuration, you will need some other
infrastructure services like [Mosquitto], [CrateDB], [InfluxDB], [Grafana] and
optionally [MongoDB].

Have fun and enjoy your data acquisition!

## Baseline setup

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Debian and Ubuntu
:link: /install/linux-debian
:link-type: doc
Install Kotori and the complete software stack from Debian packages.
:::

:::{grid-item-card} Arch Linux
:link: /install/linux-arch
:link-type: doc
Use native Arch Linux packages for the foundation services and install Kotori
from PyPI.
:::

:::{grid-item-card} Docker
:link: /install/docker
:link-type: doc
Run Kotori and the foundation services with Docker Compose or OCI images.
:::

:::{grid-item-card} macOS
:link: /install/macos
:link-type: doc
Run Kotori and the supporting services natively or with Docker.
:::

:::{grid-item-card} Python package
:link: /install/python-package
:link-type: doc
Install the Kotori package from PyPI with optional feature groups.
:::
::::

## Installation variants

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} RabbitMQ
:link: /install/rabbitmq
:link-type: doc
Use RabbitMQ with its MQTT plugin instead of Mosquitto.
:::
::::

## Production setup

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Security
:link: /install/security
:link-type: doc
Restrict database and service ports and secure the installation.
:::

:::{grid-item-card} Nginx reverse proxy
:link: /install/nginx
:link-type: doc
Publish Kotori behind an Nginx reverse proxy with TLS.
:::
::::

## Development and troubleshooting

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Development sandbox
:link: /development/sandbox
:link-type: doc
Set up a development environment and foundation services for hacking on Kotori.
:::

:::{grid-item-card} Installation troubleshooting
:link: /install/troubleshooting
:link-type: doc
Resolve issues that can occur while installing dependencies.
:::
::::

______________________________________________________________________

¹ When choosing to install from the Debian package repository, you will also be
able to receive appropriate Debian packages for Mosquitto, CrateDB, InfluxDB, and Grafana
through the [DaqZilla package repository](https://packages.elmyra.de/elmyra/foss/debian/).
This makes it easy to setup the complete DAQ system from a single package source.

² All of the Debian packages are now only available for `amd64` and `arm64`
architectures, supporting installations on Raspberry Pi, BeagleBone, Odroid,
or similar 64-bit ARM-based SBC machines going forward.

## Troubleshooting

Some effort has been done to make the installation process of Kotori and
associated software components as easy and straight forward as possible.

However, things go south sometimes so there might still be rough edges we would
love to learn about. So, please don't hesitate to drop us a note by
[opening an issue on GitHub](https://github.com/daq-tools/kotori/issues/new)
or reaching out to `support@getkotori.org`. Thank you very much.

```{toctree}
:maxdepth: 1
:hidden:
linux-debian
linux-arch
docker
macos
python-package
rabbitmq
security
nginx
troubleshooting
```
