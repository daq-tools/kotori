*********
Changelog
*********


in progress
===========
- Docs: Added the ``sphinx-llm`` Sphinx addon to generate Markdown versions of
  documentation pages and ``llms.txt`` and ``llms-full.txt`` indexes.
- Packaging: Replaced Docker Hub image builds with OCI image publishing to
  GitHub Container Registry, using the ``kotori[full]`` package group.
- Export: Fixed NetCDF export with modern ``pandas`` and ``xarray`` versions.
- HTTP: Repaired request routing compatibility with Pyramid 2
- **InfluxDB:** Added capability to acquire bulk readings in JSON format
- **DAQ:** Added capability to acquire bulk readings in compact JSON format,
  with timestamps as keys
- **DAQ:** Added decoder for acquiring bulk readings in NDJSON format
- **DAQ:** Added decoder for Fine Offset (FOSHK) weather station equipment,
  with white-label products by Ambient Weather, Ecowitt, and Froggit.
  Configure it to output data in the "metric" unit system by default.
- CrateDB: Add support for data acquisition and data export

Breaking changes
----------------

- DAQ: Obtain naive timestamps as UTC by default, instead of CET

.. _kotori-0.29.1:

2026-10-22 0.29.1
=================

- Downgraded to pandas 3.0
- Updated to python-dateutil v3
- Updated to pycparser 3.12

.. _kotori-0.29.0:

2026-10-20 0.29.0
=================

- Export: Repaired ``ggplot`` graph rendering by switching to ``plotnine``
- Export: Repaired ``png`` rendering with modern ``pandas``
- Export: Repaired ``png`` rendering with ``matplotlib >= 3.8.0``
- General: Dropped support for Python 3.7
- DAQ: Masked ``PASSKEY`` variable coming from HTTP, emitted by Ecowitt
- Python: Validated support on Python 3.15
- Grafana: Validated support with Grafana v13
- MQTT: Validated support with Mosquitto v2.1

.. _kotori-0.28.1:

2026-02-27 0.28.1
=================

- Core: Got rid of a few runtime warnings

.. _kotori-0.28.0:

2026-02-10 0.28.0
=================

.. rubric:: DAQ

- **MQTT:** Fixed error when connecting to MQTT broker without authentication credentials.
- **HTTP:** Improved export capabilities by adding parameters ``sort``, ``direction``,
  ``limit``, and ``scalar``. Thanks, @ClemensGruber.
- **Grafana/InfluxDB:** Started permitting only numeric fields to be established
  on graph panels. Other types would make the panel raise errors like
  ``InfluxDB Error: unsupported mean iterator type: *query.stringInterruptIterator``
  or ``InfluxDB Error: not executed``.

.. rubric:: Integrations

- **SensorWAN:** Added per-device addressing and topic decoding strategies. Thanks,
  @thiasB and @ClemensGruber. Examples:

  - ``mqttkit-1/device/123e4567-e89b-12d3-a456-426614174000``
  - ``mqttkit-1/channel/network-gateway-node``
- **SensorWAN:** Added the :ref:`SensorWAN 3.0 specification <sensorwan-spec>` page
  to the documentation.
- **TTN:** Added decoder for TTS/TTN (The Things Stack, The Things Network).
  Thanks, @thiasB and @u-l-m-i.
- **TTN:** Started decoding metadata from full TTN payload. Thanks, @thiasB.
- **TTN:** Added documentation about :ref:`multi-tenant connectivity <ttn-multi-tenant>`
  using only a single TTN Application. Thanks, @thiasB, @einsiedlerkrebs, and @ClemensGruber.

.. rubric:: Documentation

- Migrated to Read the Docs, see https://kotori.readthedocs.io/.
- Updated to Sphinx 9. Switched to Furo theme. Copy editing.
- Established new sections ":ref:`databases`" and ":ref:`integrations`".

.. rubric:: Maintenance

- **CI:** Validated support on Python 3.12, 3.13, 3.14.
- **CI:** Validated support for Grafana 9.5.21, 10.4.19, 11.6.9, 12.3.2.
- **Python:** Downgraded to setuptools v80 to bring back ``pkg_resources``.
- **Python:** Relaxed dependency specifications.


.. _kotori-0.27.0:

2022-11-26 0.27.0
=================

.. rubric:: DAQ

- **Core:** Adjusted logging format re. milli/microseconds
- **Core:** Improved decoding fractional epoch timestamps
- **MQTT:** Allowed connecting to individual MQTT broker per application.
- **MQTT:** Improved MQTT logging when connection to broker fails.
- **MQTT:** Made MQTT broker credential settings ``username`` and ``password`` optional.
- **MQTT:** Added documentation about running Kotori with RabbitMQ as MQTT
  broker, see :ref:`mqtt-broker-rabbitmq`.
- **Grafana:** Accompanied Grafana 8: Because accessing dashboards by slug was removed
  with Grafana 8, Kotori will now use the slug-name of the data channel for all
  of Grafana's ``uid``, ``name`` and ``title`` fields.

.. rubric:: Breaking changes

- **DAQ:** Stopped converging ``latitude`` and ``longitude`` ingress fields to tags.
  It has been implemented as a convenience case when processing LDI data,
  but it is not applicable in standard data acquisition scenarios, specifically
  when recording positions of moving objects. Thanks, @tonkenfo.

.. rubric:: Documentation

- Updated to Sphinx 5
- Added link checker and fix a few broken links

.. rubric:: Maintenance

- **CI:** Improved sandbox and CI setup, software tests and documentation
- **CI:** Validated support on Python 3.10 and 3.11
- **CI:** Validated support for Grafana 7.5.17, 8.5.15, and 9.2.6
- **CI:** Validated support for MongoDB 5.0
- **CI:** Dropped support for Python 3.5 and 3.6
- **CI:** Modernized GHA workflow recipe
- **Tests:** Removed ``nosetests`` test runner, replaced with ``pytest``
- **Build:** Used ``python -m build`` for building sdist and wheel packages
- **Python:** Updated to Twisted 22
- **Python:** Updated to NumPy 1.23 on Python >3.10
- **Python:** Replaced ``Bunch`` with ``Munch``

.. rubric:: Tests

Added software tests for exercising and validating a few advanced
end-to-end operations against the DAQ subsystem and Grafana.

- Publish single reading in JSON format to MQTT broker and proof that a
  corresponding datasource and a dashboard was created in Grafana.
- Publish two subsequent readings in JSON format to MQTT broker and
  proof that a corresponding datasource and a dashboard was first
  created and then updated in Grafana.
- Publish two subsequent readings to two different topics and proof that
  a corresponding datasource and a dashboard with two panels has been
  created in Grafana.
- Publish two subsequent readings to two different topics and proof that
  a corresponding datasource and two dashboards have been created in
  Grafana.


.. _kotori-0.26.12:

2021-10-11 0.26.12
==================
- Add support for Variometer CSV import
- CI: Use Grafana 8.2.1 and 7.5.11


.. _kotori-0.26.11:

2021-07-30 0.26.11
==================
- Add compatibility with Grafana 8


.. _kotori-0.26.10:

2021-07-29 0.26.10
==================
- Add possibility to adjust MongoDB URI in configuration file
- Fix and improve package building


.. _kotori-0.26.9:

2021-07-28 0.26.9
=================
- CI: Stop running tests for Python 3.5 on CI
- QA: Improve tests on HTTP API for data acquisition
- CI: Add testing against Python 3.9
- CI: Run tests against different versions of Mosquitto, InfluxDB and Grafana


.. _kotori-0.26.8:

2021-07-27 0.26.8
=================
- Aftermath from upgrading to Python 3:

  - Fix HTTP data acquisition once more


.. _kotori-0.26.7:

2021-07-26 0.26.7
=================
- Aftermath from upgrading to Python 3:

  - Fix Luftdaten and Hiveeyes vendor applications
  - Fix HTTP data acquisition
- Improve documentation setup


.. _kotori-0.26.6:

2021-02-17 0.26.6
=================
- Adjust ``numpy`` dependency once more to aid installation on ``arm32v7`` and ``arm64v8``.


.. _kotori-0.26.5:

2021-02-16 0.26.5
=================
- Further relax constraints on ``tables`` and ``netCDF4`` dependencies.


.. _kotori-0.26.4:

2021-02-16 0.26.4
=================
- Further relax constraints on ``cryptography`` and ``scipy`` dependencies.


.. _kotori-0.26.3:

2021-02-14 0.26.3
=================
- Relax constraint on ``bokeh`` dependency to aid installation on Python 3.5 / Debian "stretch".


.. _kotori-0.26.2:

2021-02-14 0.26.2
=================
- Relax constraint on ``matplotlib`` dependency to aid installation on Python 3.5 / Debian "stretch".


.. _kotori-0.26.1:

2021-02-14 0.26.1
=================
- Add support for Python 3.5 / Debian stretch.


.. _kotori-0.26.0:

2021-02-10 0.26.0
=================
- Improve logging for Grafana Api Client
- Fix logging when running under pytest with "--capture=no"
- Address compatibility with Grafana 7.4.0
- Fix error logging after migration to Python 3
- Overhaul package building


.. _kotori-0.25.0:

2021-01-18 0.25.0
=================
- Upgrade to Python 3


Breaking changes
----------------
1. The updated :ref:`tasmota-decoder` introduces a breaking change as the
   database field names emitted by the decoder will change.

   For example, ``AirQuality`` will now be ``SonoffSC.AirQuality``,
   ``Temperature`` might be called ``DS18B20.Temperature`` and so on.

   We have been too lazy in the past. Sorry.


Features
--------
- Honor "Time" field submitted by devices running Tasmota
- Make Tasmota decoder grok double-nested payloads from Wemos devices
- Add decoder for message payloads from Airrohr devices
- Add ``pool_size`` option to ``[influxdb]`` configuration section. Thanks, @adrianlzt!

Bugfixes
--------
- Fix logger
- Refactor decoder subsystem
- Add "lan" strategy and "basic" application
  This implements a flat MQTT topic namespace for simplifying
  addressing and getting started documentation.
- Upgrade to influxdb==5.3.0 module and fix tests

Documentation
-------------
- Update documentation, now using "Material for Sphinx" theme
- Add :ref:`kotori-faq` section
- Add FAQ sections about :ref:`data-acquisition-in-a-nutshell`,
  :ref:`grafana-vs-export` and :ref:`weewx-mqtt-faq`.
- Add FAQ section about :ref:`processing-tags`
- Update example configuration and documentation
- Improve Tasmota decoder documentation

Packaging
---------
- Improve Docker image building
- Add packaging for Ubuntu 18 Bionic Beaver

Tests
-----
- Add MQTT/InfluxDB integration tests
- Add MQTT/Grafana integration tests
- Add tests covering all timestamp formats/units
- Add tests covering the Tasmota decoder
- Add test for vendor "hiveeyes"
- Add MQTT/HTTP integration tests for HTTP data acquisition
- Add tests for HTTP API export features
- Add tests for InfluxDB tag heuristics
- Add test for publishing discrete values to MQTT
- Add tests for publishing events using MQTT and HTTP
- Add test covering telemetry from Homie
- Add test for WeeWX integration
- Add test for legacy MQTT topic suffix

Clients
-------
- Add basic data export example for Arduino/HTTP


.. _kotori-0.24.5:

2020-03-03 0.24.5
=================
- Adjust packaging again


.. _kotori-0.24.4:

2020-03-03 0.24.4
=================
- Adjust packaging again


.. _kotori-0.24.3:

2020-03-03 0.24.3
=================
- Adjust packaging again


.. _kotori-0.24.2:

2020-03-03 0.24.2
=================
- Prepare Docker image building for operating Kotori
  https://hub.docker.com/orgs/daqzilla


.. _kotori-0.24.1:

2020-03-03 0.24.1
=================
- Adjust packaging. Thanks, @RuiPinto96 and @Dewieinns!


.. _kotori-0.24.0:

2020-01-15 0.24.0
=================
- Adjust packaging for Debian stretch vs. buster
- InfluxDB adapter: Interpret "latitude/longitude" fields as tags


.. _kotori-0.23.0:

2020-01-10 0.23.0
=================
- Fix Terkin telemetry client for PHP5 to PHP7. Thanks, Markus and Christian!
- Fix sandbox installation
- Add basic support for ingesting SENSOR telemetry data from devices running
  the Sonoff-Tasmota firmware. Thanks, Roh!
- Add support for ingesting STATE telemetry data from Sonoff-Tasmota devices.
- Add documentation for the Sonoff-Tasmota Decoder
- Improve error signalling within "boot_vendors"


.. _kotori-0.22.7:

2019-02-05 0.22.7
=================
- Slightly refactor ingress timestamp processing
- Disable timestamp precision hack for WeeWX
- Fix problem with time precision detection heuristics for ingress timestamps. Thanks, Richard!


.. _kotori-0.22.6:

2019-02-04 0.22.6
=================
- Fix Metastore database connection woes


.. _kotori-0.22.5:

2019-02-04 0.22.5
=================
- Attempt to fix dependency woes with the "idna" package


.. _kotori-0.22.4:

2019-02-04 0.22.4
=================
- Fix HTTP handler after upgrade to Twisted 18.9.0
- Add missing "service_identity" module Twisted complained about and rebalance dependencies


.. _kotori-0.22.3:

2019-02-04 0.22.3
=================
- Fix Debian package dependencies


.. _kotori-0.22.2:

2019-02-04 0.22.2
=================
- Improve documentation


.. _kotori-0.22.1:

2019-02-03 0.22.1
=================
- Fix wrong Trove classifiers in ``setup.py`` blocking the upload to PyPI


.. _kotori-0.22.0:

2019-02-03 0.22.0
=================
- [io] Add "datetime" field to list of valid timestamp fields on data ingress
- [:ref:`vendor-luftdaten.info`] Move Luftdatenpumpe to https://github.com/hiveeyes/luftdatenpumpe
- Delete NaN values from ingress payload. Thanks, wtf!
- Implement UNIX Epoch time precision detection heuristics for ingress timestamps. Thanks, wtf!
- [package] Use Docker for Debian package building


.. _kotori-0.21.1:

2018-04-09 0.21.1
=================
- [io] Improve unicode support
- [io] Warn if topic could not be classified
- [io] Add "measure" topic suffix to topic classifier to retain backwards compatibility
- [grafana] Properly quote measurement names for annotations in JSON templates
- [:ref:`vendor-hiveeyes`] Add "hiveeyes" tag to all instant Grafana dashboards
- [:ref:`vendor-hiveeyes`] Improve per-node Grafana dashboard re. field name classification


.. _kotori-0.21.0:

2018-04-09 0.21.0
=================
- [core] Improve component loading robustness
- [core] Improve log level selection when (not) running with ``--debug-mqtt-driver``
- [code] Module namespace refactoring
- [io] Make MQTT client identifier more unique by adding process id
- [io] Improve resiliency when connecting to InfluxDB and Grafana
- [io] Fix MQTT error signalling
- [import] Also accept the CSV field "Date" as field containing timestamp information
- [command] Add ``kotori-selftest`` program, still in its infancy
- [firmware builder] Add "esp_root" configuration variable to example configuration file
- [package] Improve list of suggested packages to ease installing on more modern Debian distributions
- [env] Switch development environment from Docker to native
- [grafana]

  - Improve Grafana dashboard builder in the context of Hiveeyes
  - Use specific Grafana folder for stuffing instant dashboards into
  - Use topology information for deriving unique dashboard id from
  - Add basic mechanisms for taming the dashboard refresh interval
  - Refactoring. Robustness. Run GrafanaManager as service. Add worker service for taming dashboard refresh intervals.
  - Relocate template resources (.json files)
  - Subsystem refactoring
  - Implement sensible rules for dashboard refresh interval taming
  - Properly talk to Grafana 5: Fix compatibility with dashboards having ``schemaVersion`` 6 (old) vs. 16 (new)
  - Properly compute dashboard identity. Don't use the ``uid`` field for stable addressing as it is limited to 40 characters.
  - Allow unicode strings for dashboard names
  - Allow multiple graphing subsystems/managers for a single data acquisition channel driver
- [:ref:`vendor-luftdaten.info`] Improve `luftdatenpumpe.py`_

  - Add option ``--dry-run``
  - Fix filtering by station id
  - Fix access to Nominatim reverse geocoder API
  - Use "appdirs" module for computing cache location
  - Report about cache location at startup
- [:ref:`vendor-hiveeyes`] Add per-node Grafana dashboard for beekeepers. Thanks, weef!
- [doc]

  - Add comments to MqttInfluxGrafanaService regarding ingress data enrichment
  - Use ptrace.getkotori.org for documentation media assets
  - Correct GitHub repository url
  - Add documentation about Nginx reverse proxy setup
  - Add installation instructions for macOS


.. _kotori-0.20.1:

2017-05-05 0.20.1
=================
- [export] Fix raw data export
- [export] Properly apply charset encoding for data export
- [doc] Update documentation for vendors :ref:`vendor-luftdaten.info` and :ref:`vendor-weewx`


.. _kotori-0.20.0:

2017-05-04 0.20.0
=================
- Re-add export/influx.py lost during refactoring
- Fix InfluxDB UDP data acquisition
- Tap into error signalling over MQTT
- Minor updates to vendor :ref:`vendor-luftdaten.info` docs & co.


.. _kotori-0.19.1:

2017-05-03 0.19.1
=================
- Fix regression re. CSV data acquisition


.. _kotori-0.19.0:

2017-04-25 0.19.0
=================
- Vendor :ref:`vendor-luftdaten.info`:

    - Update Grafana dashboard "grafana-by-location.json". Thanks, Richard!
    - Update documentation

- Fix data convergence re. ``time`` field


.. _kotori-0.18.2:

2017-04-24 0.18.2
=================
- Attempt to improve InfluxDB write performance by using UDP protocol for vendor :ref:`vendor-luftdaten.info`


.. _kotori-0.18.1:

2017-04-24 0.18.1
=================
- Fix variable naming, references, data conversion and exception handling
- Attempt to improve InfluxDB write performance
- luftdatenpumpe: Configure Nominatim cache directory conditionally


.. _kotori-0.18.0:

2017-04-24 0.18.0
=================
- Improve InfluxDB database creation behaviour
- :ref:`vendor-luftdaten.info`:

    - Add geospatial data acquisition capabilities
    - Improve `luftdatenpumpe.py`_:

        - Generic commandline interface
        - Caching for Nominatim responses
        - Appropriate timestamp mungling
        - Documentation

    - Add ``LuftdatenGrafanaManager`` for provisioning appropriate Grafana dashboards


.. _kotori-0.17.0:

2017-04-21 0.17.0
=================
- :ref:`firmware-builder` improvements:

    - Don't pull **all** build parameters into the artefact filename
      as this might raise ``OSError: [Errno 63] File name too long``.
    - Automatically derive "MQTT_TOPIC" from telemetry channel address information
    - Update firmware builder configuration for vendor :ref:`vendor-hiveeyes`


.. _kotori-0.16.0:

2017-04-19 0.16.0
=================
- Add standalone program `luftdatenpumpe.py`_
  to request data from `live data API of luftdaten.info <https://api.luftdaten.info/static/v1/data.json>`_,
  enrich geospatial information and publish to MQTT bus. Thanks, Richard!
- Add documentation and configuration for vendor :ref:`vendor-luftdaten.info`. Thanks again, Richard!
- Fix HTTP routing for :ref:`firmware-builder`
- Fix python module dependency woes re. OpenSSL on Darwin vs. Linux
- Make Kotori run even without having ``pandas`` installed (w/o ``export`` extras)
- Improve error logging in bootstrapping phase
- Add support for architecture "ESP" to :ref:`firmware-builder`
- Make transaction logging interval configurable, default to 60 seconds to reduce log traffic significantly
- Add vendor :ref:`vendor-weewx`: Tune MQTT data acquisition to support the weeWX_ weather station software. Thanks, Jan!


.. _kotori-0.15.0:

2017-03-29 0.15.0
=================
- Add CSV convenience for importing data from http://archive.luftdaten.info/
- Fix CSV import exception handling


.. _kotori-0.14.3:

2017-03-22 0.14.3
=================
- Properly use MQTT authentication also when publishing MQTT messages received via HTTP


.. _kotori-0.14.2:

2017-03-22 0.14.2
=================
- Fix setup.py again


.. _kotori-0.14.1:

2017-03-22 0.14.1
=================
- Fix setup.py


.. _kotori-0.14.0:

2017-03-21 0.14.0
=================
- Connect to the MQTT broker with authentication (default: kotori/kotori)
  to be able to apply Mosquitto ACLs to distinct MQTT topics. Thanks, Alex!


.. _kotori-0.13.0:

2017-03-20 0.13.0
=================
- Concurrency improvements: Don’t use the main reactor thread for
  MQTT message processing, use a different thread pool instead.


.. _kotori-0.12.3:

2017-03-20 0.12.3
=================
- Ubuntu 16.04 compatibility: Nail some more Python dependency modules. Thanks, Alex!


.. _kotori-0.12.2:

2017-03-20 0.12.2
=================
- Work on Ubuntu 16.04 compatibility: Nail some more Python dependency modules


.. _kotori-0.12.1:

2017-03-20 0.12.1
=================
- Add Python dependency ``python-dateutil``


.. _kotori-0.12.0:

2017-03-16 0.12.0
=================
- Tap into data transmission from Homie_-based sensor nodes for ESP8266 (e.g. `node-wifi-mqtt-homie.ino`_).
  See also :ref:`json-homie`. Thanks, Alex!


.. _kotori-0.11.5:

2017-03-16 0.11.5
=================
- Prepare CSV import of http://archive.luftdaten.info/. Thanks, Richard!

    - Allow semicolon (``;``) as separator for CSV import
    - Allow CSV field ``timestamp`` as alias for datetime

- Publish Grafana v4.2.0-beta1 debian packages to package repository,
  see :ref:`foundation-packages` and :ref:`setup-debian`.

- Fix SSL runtime dependency woes ``AttributeError: 'module' object has no attribute 'OP_NO_TLSv1_1'``
  with Twisted-17.1.0 vs. python-openssl vs. pyOpenSSL. Thanks, Matthias!


.. _kotori-0.11.4:

2017-02-12 0.11.4
=================
- Don’t always send http responses as text/plain
- Catch MongoDB database errors, log and respond appropriately


.. _kotori-0.11.3:

2017-02-12 0.11.3
=================
- Upgrade some Python modules


.. _kotori-0.11.2:

2017-02-12 0.11.2
=================
- Fix Grafana dashboard builder for vendor :ref:`vendor-hiveeyes`


.. _kotori-0.11.1:

2017-02-01 0.11.1
=================
- Data export: Fix addressing with relative timestamp, e.g. /data.txt?from=now-30d
  as well as proper handling of ``include`` and ``exclude`` url parameters


.. _kotori-0.11.0:

2017-01-31 0.11.0
=================
- Get rid of ``/bus/mqtt`` in URI for HTTP API
- Delegate MQTT message processing to separate thread
- Run ``CREATE DATABASE`` only once to improve performance
- Accept timestamp field ``time`` from sensor readings
- Improve HTTP ingress channel performance, use appropriate worker threading
- Add data acquisition channel using CSV over HTTP for single and bulk readings
- Make CSV import format compatible with data from Open Hive and Beelogger. Cheers Clemens and Markus!
- Grafana Dashboard builder subsystem

    - Improve robustness
    - Add new fields to existing panels on demand. Thanks, Smilie!
    - Improve panel generator for vendor :ref:`vendor-hiveeyes`

- Refactor data transformation machinery subsystems
- Add API endpoints and routing for creating timeseries annotations
- Start introducing :ref:`MQTT content type signalling <hiveeyes:topology-spec-0.2>`
- Drop support for InfluxDB 0.8
- Verify compatibility against InfluxDB 1.1.1, see also:

    - https://archive.docs.influxdata.com/influxdb/v1.1/administration/differences/
    - https://github.com/influxdata/influxdb/blob/v1.8.10/CHANGELOG.md#v111-2016-12-06

- Verify compatibility against Grafana 4.1.1, see also:

    - https://grafana.com/blog/2016/12/12/grafana-4.0-stable-release/
    - https://web.archive.org/web/20190331043137/http://docs.grafana.org/guides/whats-new-in-v4/
    - https://web.archive.org/web/20190331043137/http://docs.grafana.org/guides/whats-new-in-v4-1/
    - https://github.com/grafana/grafana/blob/v4.6.5/CHANGELOG.md#411-2017-01-11

- Add ``mongod`` as Debian package dependency, required for CSV acquisition support

- Improve documentation
- Improve logging


.. _kotori-0.10.10:

2016-10-31 0.10.10
==================
- Fix Debian package re. superfluous ``local`` folder containing a redundant Python virtualenv. Thanks Smilie!
- Fix receiving discrete measurements via MQTT. Thanks Karsten and Clemens!
- Update Git repository url for hacking on Kotori
- Improve documentation


.. _kotori-0.10.9:

2016-07-12 0.10.9
=================
- Documentation updates, add system diagrams to vendor :ref:`vendor-hiveeyes`
- Export csv and json data with ISO format timestamps to satisfy dygraphs rendering in Firefox
- Don't add "pad=true" or "backfill=true" when "interpolate=true" parameter was obtained from URL
- Improve robustness of http api parameter evaluation and passing
- Improve Vega asset loading: Use https resources, better safe than sorry
- Add export format ".tsv" (text/tab-separated-values)


2016-07-10 0.10.7
=================
- Update documentation
- Rebuild without having "ggplot" installed on the build host


2016-07-10 0.10.6
=================
- Fix timeseries plotting by using ``pad`` and ``backfill`` appropriately
- Add export parameters "exclude", "include", "interpolate" and "sorted"
- Fix data routing and processing
- Add license to documentation
- Quick hack for making :ref:`firmware-builder` endpoint not convert numeric values to floats
- Packaging fixes


.. _kotori-0.10.5:

2016-07-05 0.10.5
=================
- Attempt to fix huge dependency chain when installing with --install-recommends --install-suggests


2016-07-05 0.10.4
=================
- Fix missing runtime dependency "simplejson" (required by cornice)


2016-07-02 0.10.3
=================
- Use matplotlib ``agg`` backend
- Improve ggplot rendering context, add font for rendering xkcd theme
- Upgrade to pandas 0.18.1


2016-07-02 0.10.2
=================
- Honor https scheme in reverse proxy setups
- Packaging: Remove Python dependency on crossbar, can be installed through ``pip install crossbar==0.13.0``
- Packaging: Depend on more distribution packages to reduce package size


2016-07-01 0.10.1
=================

Packaging
---------
- Fix Debian runtime dependencies

Data export
-----------
- Always emit lowercase values from ``WanBusStrategy.sanitize_db_identifier()``
- When querying InfluxDB, quote table name (series/measurement) if identifier starts with a numeric value
- Add "exclude" parameter to HTTP API for mitigating scaling/outlier problems when plotting
- Fix "Excel worksheet name must be <= 31 chars." by introducing "compact" title


.. _kotori-0.10.0:

2016-06-29 0.10.0
=================
- Flexible InfluxDB data export and plotting machinery through HTTP,
  see :ref:`data-export` and :ref:`http-api-export`.
- Some words about the background and configuration of the :ref:`firmware-builder`.


.. _kotori-0.9.0:

2016-06-17 0.9.0
================
- Add :ref:`firmware-builder` for automated builds
  of Arduino projects for vendor :ref:`vendor-hiveeyes`.


.. _kotori-0.8.0:

2016-06-06 0.8.0
================

General
-------
- Add HTTP-to-MQTT protocol forwarder component, see :ref:`forward-http-to-mqtt`
- Add Terkin PHP, a HTTP API library for :ref:`daq-php`, supports PHP5 and PHP4
- Relocate configuration blueprints in etc/examples

Bugfixes
--------
- Update default credentials for Grafana 3.x compatibility (admin/admin)
- Start HTTP server service only once, even when having multiple HTTP-to-X forwarders defined

Documentation
-------------
- Improve: Software releasing, package building and publishing. Both amd64 and armhf.
  See :ref:`kotori-release`, :ref:`kotori-build` and :ref:`setup-debian`.
- Improve: :ref:`getting-started`, :ref:`vendor-hiveeyes` and :ref:`setup-arch-linux`
- Add licenses AGPL 3.0 and EUPL 1.2
- Start :ref:`grafana-handbook` and :ref:`kotori-handbook` with appropriate clients
- Improve :ref:`application-mqttkit`
- Add :ref:`sawtooth-signal`
- Add :ref:`mosquitto-on-osx`
- Various improvements across the board
- Add a whole section about :ref:`data-acquisition` to the handbook providing
  a tour around the different ways to transmit telemetry data.
  This is Terkin in the belly of Kotori.


.. _kotori-0.7.1:

2016-05-22 0.7.1
================
- Update default credentials for Grafana 3.x in Kotori configuration (admin/admin)


2016-05-22 0.7.0
================

Vendor :ref:`vendor-hiveeyes`
-----------------------------
- Integrate and absorb communication style and subsystems of :ref:`vendor-hiveeyes`/:ref:`beradio` into core
- Refactor into generic Twisted service *MqttInfluxGrafanaService*,
  then implement the :ref:`vendor-hiveeyes` vendor application on top of it

Vendor :ref:`vendor-lst`
------------------------
- Improve command line tooling per ``lst-message <channel> info``:
  Display common information about a data channel like the
  configuration object and the names of all structs.
- Improve logging and debugging
- Optionally put legend on the right hand side of the graph

General
-------
- Improve configuration, logging, debugging and documentation
- Improve internal settings handling and application bootstrapping
- Introduce service-in-service infrastructure
- Make default Grafana panel not use ``steppedLines: true``,
  smooth lines are more beautiful when displaying sine curves
- Add *MqttKitApplication*, a generic application modeled after
  and using the :ref:`vendor-hiveeyes` vendor infrastructure
- Add *PahoMqttAdapter*: Migrate from `twisted-mqtt`_ to the
  *Eclipse Paho MQTT Python client library* `paho-mqtt`_,
  to enable running more than one MQTT adapter instance
- Introduce concept of "applications", which are native Twisted services
  and can be bootstrapped by defining them in the configuration file
- Add composite application completely declared by configuration settings
- Adapt :ref:`vendor-hydro2motion` and :ref:`vendor-lst` to infrastructure changes
- Upgrade libraries Twisted, autobahn, crossbar, msgpack and influxdb
- Improve Grafana gracefulness when finding a corrupt panel
- Overhaul configuration subsystem
- Try to reconnect to MQTT broker in interval if initial connection fails
- Add license, improve packaging and package publishing

Documentation
-------------
- Document how to :ref:`run-on-pypy`
- Improve documentation at :ref:`kotori-about` and :ref:`kotori-readme`
- Add CSS3 Hexagon Buttons 1.0.1 and more static assets
- Add Entypo pictograms by Daniel Bruce


2016-03-27 0.6.0
================

Vendor :ref:`vendor-lst`
------------------------
- resolve collision on parsed C header files when using identical filenames for different channels
- add project "proptest"

Vendor :ref:`vendor-hiveeyes`
-----------------------------
- improve configuration file ``hiveeyes.ini`` and logging
- fix Grafana panel creation re. Grafana 2.6.0 compatibility, Grafana 2.1.3 still works though
- fix Grafana panel creation re. InfluxDB select expression
- don’t put global realm ``hiveeyes`` into Grafana dashboard name
- improve Grafana panel automation
- accept single values on mqtt topic
- tune the default Grafana dashboard and panel
- documentation updates

Packaging
---------
- Modularize python dependencies into extra features
- Debian packaging using FPM

    - Read designated package version from setup.py
    - Use virtualenv-tools for relocating virtualenvs
    - Add systemd service configuration file

Miscellaneous
-------------
- Documentation refactoring and improvements


2015-11-26 0.5.1
================
- overhaul configuration files, activate ``hydro2motion`` channel with vendor :ref:`vendor-lst`
- fix hydro2motion re. database authentication
- lst: improve documentation


2015-11-26 0.5.0
================

Vendor :ref:`vendor-lst`
------------------------
- add sattracker application
- fix WAMP serialization error when publishing binary data (e.g. "char 0x9c") by using MsgPack serialization
- augment c source file before compilation re. ``#include "mbed.h"`` vs. ``#include "stdint.h"``
- parse transformation rules from source code annotation
- apply transformation rules before publishing to software bus
- fix grafana dashboard update when having no panels
- nasty hack to get proper struct initializer data from CParser results
- show ``average`` column in Grafana
- flexible compiler detection re. Linux vs. Mac OSX (MacPorts)
- improve error handling when using interactive commands
- explicitly convert values to float when evaluating SymPy expressions
- influxdb: prevent float<->integer casting errors by converting all numerical values to float
- upgrade to python influxdb-2.10.0
- rename ``etc/lst-h2m.ini`` to ``etc/lst.ini``
- generalize h2m-message and sattracker-message into lst-message
- specify configuration file via KOTORI_CONFIG environment variable
- add ``lst-message list-channels`` command
- wording: change ``application`` to ``channel``
- refactor configuration mechanics


.. _v0.4.0:

2015-11-20 0.4.0
================

Proof-of-concept for vendor :ref:`vendor-lst`
---------------------------------------------
- add struct definitions of h2m project
- add basic udp message sender in c++ based on h2m struct definitions
- add infrastructure for parsing schema mappings from c/c++ header files based on pyclibrary
- instantiate structs from compiled c/c++ header files/libraries
- introduce struct registry for bookkeeping and runtime dispatching
- decouple lst/h2m specific struct registry behavior based on ID attribute
- add initial docs about lst/h2m spikes
- properly tweak "h2m_structs.h" to be grokked by patched pyclibrary
- make message receiving actually work in dry-dock, improve pretty-printing
- add command line entrypoint ``h2m-message`` with ``decode`` and ``info`` actions
- implement ``h2m-message send``
- lst main application component: receive, decode and store binary messages
- automatic Grafana dashboard- and panel creation

General improvements
--------------------
- add release and documentation infrastructure through Makefile targets
- fix panel generation for vendor hiveeyes
- use nanosecond time precision with InfluxDB
- lst: honour struct field order in Grafana
- add more details to Grafana dashboard panels
- improve error messages ``h2m-message send/decode``
- generalize c library adapter, multi-project capabilities for vendor lst


.. _Kotori 0.3.2:

2015-11-06 0.3.2
================

Proof-of-concept for vendor :ref:`vendor-hiveeyes`
--------------------------------------------------
- upgrade foundation libraries: Twisted, Autobahn, Crossbar
- receive messages via MQTT and store data points into InfluxDB
- storage: add support for InfluxDB 0.9
- storage: minor tweaks to enable influxdb database authentication
- receive telemetry data from BERadio
- grafana datasource- and dashboard automation
- Sort "collect_fields" result before passing to grafana manager

Vendor :ref:`vendor-hydro2motion`
---------------------------------
- refactor hydro2motion code

User interface
--------------
- add frontend foundation based on Pyramid web framework
- add jQuery, Bootstrap, Fontawesome, html5shiv and respond.js
- add material design for bootstrap
- add prototype html based on SB Admin 2 bootstrap template
- add modernizr and underscore
- add foundation for page transitions from codrops
- http: cache really static resources longer than volatile ones
- ui: add pages with page transitions, about content, etc.

General improvements
--------------------
- refactor project layout
- use configuration file instead of hardcoded configuration values
- improve logging


2015-05-21 0.2.2
================
- hydro2motion: production improvements from May 2015 in Rotterdam


2015-05-01 0.2.1
================

Vendor :ref:`vendor-hydro2motion`
---------------------------------
- ui: set map position to Munich
- ui: add lat long conversion
- backend: use InfluxDB on localhost
- backend: process complete Fuelcell telemetry data package


2015-04-24 0.2.0
================

Proof-of-concept for vendor :ref:`vendor-hydro2motion`
------------------------------------------------------
- ui: add d3 and rickshaw
- ui: add timeseries prototype
- ui: add cbuffer.js
- ui: use ringbuffer for telemetry data
- backend: more convenient default setting: listen on all interfaces
- sensors: add temp sensor
- backend: store telemetry data to sqlite database
- middleware: reduce lag because of debug messages
- middleware: disable heartbeat
- backend: add mongodb adapter
- ui: add leaflet map
- ui: fix image baseurl for leaflet.js
- ui: add marker to leaflet widget
- ui: be graceful to old wire format for telemetry data
- backend: store latitude and longitude into databases
- ui: mapview: let the marker follow the position (map.panTo), but disable it
- backend: add database adapter for InfluxDB and some documentation along the lines
- improve documentation


2015-03-18 0.1.1
================
- ui/backend: add persistent configuration store
- ui: add bootstrap-editable css
- namespace refactoring from ilaundry.node to kotori.node
- upgrade javascript libraries to autobahn 0.10.1, add crossbar configuration
- partial upgrade to autobahn 0.10.1
- backend: add udp adapter


2014-01-21 0.1.0
================
- node: reactivate heartbeat
- node: mplayer user-agent hack for correctly spelling umlauts
- ui: indicate motion activity from node
- ui: indicate node online/offline state
- ui: indicate privacy mode
- ui: button for toggling operator presence
- ether: refactored node registration, send hostname along
- ui: layout refactoring, display more details


2014-01-13 0.0.4
================
- ui: introduce Bootstrap, jQuery, underscore, etc.
- ui: reflect multinode capabilities


2014-01-13 0.0.3
================
- modularized into three components: master, node, web
- single-daemon mode
- first feature set on top of Adafruit_BBIO.GPIO


2014-01-05 0.0.2
================
- Multiple nodes for real [NodeRegistry]


2014-01-05 0.0.1
================

Proof-of-concept for vendor :ref:`vendor-ilaundry`
--------------------------------------------------
- Two daemons: master service and node service
- Communication infrastructure on top of Autobahn using PubSub
- Text-to-speech on top of Google Translate TTS
- Basic HTML Dashboard GUI for sending text messages

