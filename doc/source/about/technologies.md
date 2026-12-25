---
orphan: true
---

```{include} ../_resources.md
```

(kotori-technologies)=

# Technologies

## Introduction

The system is based on a number of fine infrastructure components and
technologies and supports a number of protocols in one way or another.
Standing on the shoulders of giants.

## Details

### Infrastructure components

- [Kotori], a data acquisition, graphing and telemetry toolkit
- [Grafana], a graph and dashboard builder for visualizing time series metrics
- [CrateDB], a time series database with document features and more ¹
- [InfluxDB], a time series database ¹
- [Mosquitto], an MQTT message broker
- [MongoDB], a document store (optional) ²³

¹ Kotori can either use CrateDB or InfluxDB as time series database.

² MongoDB is only required when doing CSV data acquisition, so it is completely

optional for regular operations of Kotori.

³ As MongoDB - strictly speaking - stopped being free software recently (2018/2019),

it will probably be phased out gradually and replaced by 

[PostgreSQL]

 or 

[CrateDB]

.

### Supported protocols

- [MQTT], a lightweight, publish-subscribe, machine to machine network protocol.
- [HTTP], the ubiquitous application layer protocol for distributed, collaborative, hypermedia information systems.
- [WebSocket], a computer communications protocol, providing full-duplex communication channels over a single TCP connection.
- [WAMP], a WebSocket subprotocol offering routed RPC and PubSub.
- Socket-based [TCP], [UDP].

### Runtime components

- [Twisted], an event-driven network programming framework
- [Autobahn], open-source implementations of the Web Application Messaging Protocol ([WAMP])
