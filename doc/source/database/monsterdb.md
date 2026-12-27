```{include} ../_resources.md
```

(database-monsterdb)=

# MonsterDB

## About

[MonsterDB] is a Rust database for time-series data, SQL, and JSON. It ingests
sensor readings via Influx Line Protocol, stores compressed columns in Apache
Parquet, and supports SQL, InfluxQL, and PromQL queries. It includes a built-in
web console and clustering support.

## Details

This section summarizes MonsterDB's data model and query interface.

### Data model

MonsterDB stores time-series measurements as tables. Each table has an optional
set of text tags, one or more fields, and a timestamp. Points are identified by
their measurement, complete tag set, and timestamp. The first valid Influx Line
Protocol batch can create a measurement and infer columns automatically.

Kotori maps its storage `database` identifier to a MonsterDB database and its
`measurement` identifier to a MonsterDB time-series table. MonsterDB's default
lab configuration uses the `lab` database.

### Query interface

#### Protocols

- **InfluxDB 1.8 API** on port `8086`: Line Protocol writes at `/write`,
  InfluxQL queries at `/query`, and status at `/ping`.
- **PostgreSQL wire protocol** on port `8087` for SQL and transactions.
- **Management API and web console** on port `8089`, including GraphQL at
  `/graphql`.

#### Languages

- [Influx Line Protocol] for writing time-series points.
- [InfluxQL] for querying measurements and tags.
- SQL and PromQL for additional query and analytics capabilities.

Kotori uses the InfluxDB 1.8 compatibility API for data acquisition and export.
It provisions Grafana's built-in InfluxDB datasource in InfluxQL mode.

### Compatibility

MonsterDB implements an InfluxDB 1.8 compatibility profile covering:

- Line Protocol writes with `ns`, `us`, `ms`, `s`, `m`, and `h` precision.
- `SELECT` queries with quoted identifiers, tag and time predicates, aliases,
  `GROUP BY time(...)`, `fill(...)`, and aggregates such as `mean`, `sum`,
  `count`, `min`, `max`, `first`, `last`, `spread`, and `stddev`.
- Discovery queries including `SHOW DATABASES`, `SHOW MEASUREMENTS`,
  `SHOW FIELD KEYS`, `SHOW TAG KEYS`, and `SHOW TAG VALUES`.
- Grafana's built-in InfluxDB datasource in InfluxQL mode.

Flux queries and InfluxDB 2.x management APIs are not supported by MonsterDB.

## Configuration

Configure Kotori to use MonsterDB as its time series database:

```ini
[monsterdb]
host                = localhost
port                = 8086
admin_port          = 8089
# username          = lab
# password          = secret
# token             = mdb_...
# auto_create_database = true
```

When a write targets an unknown database, Kotori creates it through MonsterDB's
GraphQL management API on `admin_port` before retrying the write. Set
`auto_create_database = false` when databases are provisioned separately, or
provide credentials with catalog write permissions for automatic creation.

Configure a data export forwarder using the `monsterdb` target scheme:

```ini
[monsterdb.data-export]
enable          = true

type            = application
application     = kotori.io.protocol.forwarder:boot

realm           = monsterdb
source          = http:/api/{realm:monsterdb}/{network:.*}/{gateway:.*}/{node:.*}/{slot:(data|event)}.{suffix} [GET]
target          = monsterdb:/{database}?measurement={measurement}
transform       = kotori.daq.strategy.wan:WanBusStrategy.topology_to_storage,
                  kotori.io.protocol.monsterdb:QueryTransformer.transform
```

## Quick example

Create and start a local MonsterDB node:

```shell
monsterdb init --dir monsterdb-local
monsterdb serve --config monsterdb-local/node.yaml --bootstrap
```

Send a measurement using Kotori's HTTP acquisition API:

```shell
http POST http://localhost:24642/api/monsterdb/testdrive/area42/node1/data \
  temperature:=25.26 humidity:=51.8
```

Query the measurement using MonsterDB's InfluxQL endpoint:

```shell
http GET http://localhost:8086/query \
  db==lab \
  q=='SELECT * FROM area42_node1_sensors'
```

Query the same points using SQL through MonsterDB's PostgreSQL endpoint:

```shell
psql -h 127.0.0.1 -p 8087 -U lab -d lab \
  -c 'SELECT * FROM area42_node1_sensors ORDER BY time DESC LIMIT 5'
```

[influx line protocol]: https://docs.influxdata.com/influxdb/v1.8/write_protocols/line_protocol_tutorial/
[influxql]: https://docs.influxdata.com/influxdb/v1.8/query_language/
[monsterdb]: https://github.com/vogler75/monster-db
