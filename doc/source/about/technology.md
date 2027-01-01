---
orphan: true
---

```{include} ../_resources.md
```

(kotori-technologies)=

# Technologies

Kotori builds on established infrastructure components and supports a range of
protocols and payload formats.

## Infrastructure components

- [Kotori], a data acquisition, graphing and telemetry toolkit
- [Grafana], a graph and dashboard builder for visualizing time series metrics
- [CrateDB], a time series database with document features
- [InfluxDB], a time series database
- [Mosquitto], an MQTT message broker
- [MongoDB], a document store, required only for CSV data acquisition

Kotori uses either CrateDB or InfluxDB as its time series database.

## Supported protocols

- [MQTT], a lightweight publish-subscribe machine-to-machine network protocol
- [HTTP], the application layer protocol for distributed hypermedia systems
- [WebSocket], a full-duplex communication protocol over a single TCP connection
- [WAMP], a WebSocket subprotocol offering routed RPC and PubSub
- Socket-based [TCP] and [UDP]

## Runtime components

- [Twisted], an event-driven network programming framework
- [Autobahn], open-source implementations of the Web Application Messaging
  Protocol ([WAMP])
