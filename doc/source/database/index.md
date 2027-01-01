```{include} ../_resources.md
```

(databases)=
(kotori-databases)=

# Databases

Database adapter components know about vendor-specific dialects and optimal
communication strategies for time series databases.

This documentation section enumerates the collection of database adapters
shipped with Kotori. Adding more adapters is possible.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} CrateDB
:link: /database/cratedb
:link-type: doc
CrateDB is a distributed and scalable SQL database for storing and analyzing
massive amounts of data in near real-time.
:::

:::{grid-item-card} InfluxDB
:link: /database/influxdb
:link-type: doc
InfluxDB is a scalable datastore and time series platform for metrics, events,
and real-time analytics.
:::

:::{grid-item-card} MongoDB
:link: /database/mongodb
:link-type: doc
MongoDB is a document database designed for ease of application development and
scaling.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
cratedb
influxdb
mongodb
```
