# Releasing and packaging

This section describes how to cut a new release, how to build and publish
Kotori packages, and how to add foundation packages like CrateDB, InfluxDB,
and Grafana to the same package repositories.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Make a new release
:link: /development/releasing/release
:link-type: doc
Update the changelog, bump the version, and tag the release.
:::

:::{grid-item-card} Packaging
:link: /development/releasing/packaging
:link-type: doc
Build and publish Kotori packages.
:::

:::{grid-item-card} Add foundation packages
:link: /development/releasing/foundation
:link-type: doc
Publish Mosquitto, CrateDB, InfluxDB, and Grafana packages to the repository.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
release
packaging
foundation
```
