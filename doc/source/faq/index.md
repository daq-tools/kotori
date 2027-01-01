```{include} ../_resources.md
```

(kotori-faq)=

# FAQ

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Data acquisition in a nutshell
:link: /faq/acquisition
:link-type: doc
How data is imported into the database through MQTT and HTTP.
:::

:::{grid-item-card} Application configuration
:link: /faq/mqttkit-application
:link-type: doc
How application configuration objects map to data acquisition applications.
:::

:::{grid-item-card} Grafana vs. data export
:link: /faq/grafana-vs-export
:link-type: doc
Why data export is needed alongside Grafana dashboards.
:::

:::{grid-item-card} Processing InfluxDB tags
:link: /faq/processing-tag
:link-type: doc
How ingress field names are processed as InfluxDB tags.
:::

:::{grid-item-card} The payload format
:link: /faq/payload-format
:link-type: doc
Field names recognized as timestamps and payload conventions.
:::

:::{grid-item-card} Ingesting weather data from WeeWX
:link: /faq/weewx
:link-type: doc
Ingest WeeWX data over MQTT, reference station fields, and export data.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:
acquisition
mqttkit-application
grafana-vs-export
processing-tag
payload-format
weewx
```
