# Changelog

## Unreleased

### Fixed

- **Documentation:** Kept the README chart recorder illustration and JetBrains
  logo legible in light and dark themes by giving their variants background
  plates and serving local logo assets.

## 2027-01-01 v0.31.0

### Changed

- **Documentation:** Restructured the documentation navigation into Start,
  Handbook, and Project sections, with card-based overviews for installation,
  client, and handbook pages.
- **Documentation:** Renamed documentation sections and pages to singular URL
  paths and added redirects for moved pages.
- **Documentation:** Served gallery images as local WebP assets with light and
  dark variants where needed.
- **Documentation:** Switched setup instructions to use `uv pip install` and
  `uv venv`.
- **Documentation:** Served the landing page illustration as local WebP
  assets for light and dark mode.
- **Packaging:** Built OCI wheel packages on the same Red Hat UBI10 Python 3.14
  minimal base image as the runtime image.
- **Packaging:** Migrated package metadata from `setup.py` to `pyproject.toml`.
- **Packaging:** Replaced legacy Debian and Ubuntu packaging targets with
  Debian bookworm, trixie, and forky, and Ubuntu noble and resolute.
- **Packaging:** Updated OCI container images to use Python 3.14.
- **Packaging:** Published OCI images to Docker Hub, Quay, and GitHub Container
  Registry.

### Security

- **Packaging:** Hardened OCI images by updating vulnerable dependencies,
  removing build tooling, and running as a non-root user.
- **Packaging:** Switched OCI runtime images to Red Hat UBI10 Python 3.14
  minimal and removed `mosquitto-clients` to reduce base image vulnerabilities.

(kotori-0-30-0)=

## 2026-12-26 0.30.0

### Added

- **CrateDB:** Added support for data acquisition and data export.
- **DAQ:** Added capability to acquire bulk readings in JSON format.
- **DAQ:** Added capability to acquire bulk readings in compact JSON format,
  with timestamps as keys.
- **DAQ:** Added decoder for acquiring bulk readings in NDJSON format.
- **DAQ:** Added decoder for Fine Offset (FOSHK) weather station equipment, with
  white-label products by Ambient Weather, Ecowitt, and Froggit. Configure it to
  output data in the "metric" unit system by default.
- **Documentation:** Added the `sphinx-llm` Sphinx addon to generate Markdown
  versions of documentation pages and `llms.txt` and `llms-full.txt` indexes.

### Changed

- **DAQ:** Treated naive timestamps as UTC by default, instead of CET.
- **Documentation:** Migrated documentation from reStructuredText to MyST
  Markdown.
- **Grafana:** Validated support with Grafana v13.4.
- **Packaging:** Replaced Docker Hub image builds with OCI image publishing to
  GitHub Container Registry, using the `kotori[full]` package group.

### Fixed

- **Export:** Fixed NetCDF export with modern `pandas` and `xarray` versions.
- **HTTP:** Repaired request routing compatibility with Pyramid 2.
- **Packaging:** Restricted the OCI `latest` tag to tagged releases, excluding
  nightly and branch builds.

### Security

- **Export:** Replaced dynamic evaluation of request parameters with strict
  validation for relative datetime expressions and plot themes.

(kotori-0-29-1)=

## 2026-10-22 0.29.1

### Changed

- **Python:** Downgraded to pandas 3.0.
- **Python:** Updated to pycparser 3.12.
- **Python:** Updated to python-dateutil v3.

(kotori-0-29-0)=

## 2026-10-20 0.29.0

### Changed

- **Grafana:** Validated support with Grafana v13.
- **MQTT:** Validated support with Mosquitto v2.1.
- **Python:** Validated support on Python 3.15.

### Removed

- **General:** Dropped support for Python 3.7.

### Fixed

- **Export:** Repaired `ggplot` graph rendering by switching to `plotnine`.
- **Export:** Repaired `png` rendering with `matplotlib >= 3.8.0`.
- **Export:** Repaired `png` rendering with modern `pandas`.

### Security

- **DAQ:** Masked `PASSKEY` variable coming from HTTP, emitted by Ecowitt.

(kotori-0-28-1)=

## 2026-02-27 0.28.1

### Fixed

- **Core:** Got rid of a few runtime warnings.

(kotori-0-28-0)=

## 2026-02-10 0.28.0

### Added

- **SensorWAN:** Added per-device addressing and topic decoding strategies.
  Thanks, @thiasB and @ClemensGruber. Examples:

  - `mqttkit-1/device/123e4567-e89b-12d3-a456-426614174000`
  - `mqttkit-1/channel/network-gateway-node`
- **SensorWAN:** Added the {ref}`SensorWAN 3.0 specification <sensorwan-spec>`
  page to the documentation.
- **TTN:** Added decoder for TTS/TTN (The Things Stack, The Things Network).
  Thanks, @thiasB and @u-l-m-i.
- **TTN:** Added documentation about
  {ref}`multi-tenant connectivity <ttn-multi-tenant>` using only a single TTN
  Application. Thanks, @thiasB, @einsiedlerkrebs, and @ClemensGruber.
- **TTN:** Started decoding metadata from full TTN payload. Thanks, @thiasB.

### Changed

- **CI:** Validated support for Grafana 9.5.21, 10.4.19, 11.6.9, 12.3.2.
- **CI:** Validated support on Python 3.12, 3.13, 3.14.
- **Documentation:** Established new sections "{ref}`databases`" and
  "{ref}`integrations`".
- **Documentation:** Migrated to Read the Docs, see
  <https://kotori.readthedocs.io/>.
- **Documentation:** Updated to Sphinx 9. Switched to Furo theme. Copy editing.
- **Grafana/InfluxDB:** Started permitting only numeric fields to be established
  on graph panels. Other types would make the panel raise errors like
  `InfluxDB Error: unsupported mean iterator type: *query.stringInterruptIterator`
  or `InfluxDB Error: not executed`.
- **HTTP:** Improved export capabilities by adding parameters `sort`,
  `direction`, `limit`, and `scalar`. Thanks, @ClemensGruber.
- **Python:** Downgraded to setuptools v80 to bring back `pkg_resources`.
- **Python:** Relaxed dependency specifications.

### Fixed

- **MQTT:** Fixed error when connecting to MQTT broker without authentication
  credentials.

(kotori-0-27-0)=

## 2022-11-26 0.27.0

### Added

- **MQTT:** Allowed connecting to individual MQTT broker per application.

### Changed

- **Build:** Used `python -m build` for building sdist and wheel packages.
- **CI:** Improved sandbox and CI setup, software tests and documentation.
- **CI:** Modernized GHA workflow recipe.
- **CI:** Validated support for Grafana 7.5.17, 8.5.15, and 9.2.6.
- **CI:** Validated support for MongoDB 5.0.
- **CI:** Validated support on Python 3.10 and 3.11.
- **Core:** Adjusted logging format re. milli/microseconds.
- **Core:** Improved decoding fractional epoch timestamps.
- **DAQ:** Stopped converging `latitude` and `longitude` ingress fields to tags.
  It has been implemented as a convenience case when processing LDI data, but it
  is not applicable in standard data acquisition scenarios, specifically when
  recording positions of moving objects. Thanks, @tonkenfo.
- **Documentation:** Added link checker and fix a few broken links.
- **Documentation:** Updated to Sphinx 5.
- **Grafana:** Accompanied Grafana 8: Because accessing dashboards by slug was
  removed with Grafana 8, Kotori will now use the slug-name of the data channel
  for all of Grafana's `uid`, `name` and `title` fields.
- **MQTT:** Added documentation about running Kotori with RabbitMQ as MQTT
  broker, see {ref}`mqtt-broker-rabbitmq`.
- **MQTT:** Improved MQTT logging when connection to broker fails.
- **MQTT:** Made MQTT broker credential settings `username` and `password`
  optional.
- **Python:** Replaced `Bunch` with `Munch`.
- **Python:** Updated to NumPy 1.23 on Python >3.10.
- **Python:** Updated to Twisted 22.
- **Tests:** Added software tests for exercising and validating a few advanced
  end-to-end operations against the DAQ subsystem and Grafana:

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

### Removed

- **CI:** Dropped support for Python 3.5 and 3.6.
- **Tests:** Removed `nosetests` test runner, replaced with `pytest`.

(kotori-0-26-12)=

## 2021-10-11 0.26.12

### Added

- **Import:** Add support for Variometer CSV import.

### Changed

- **CI:** Use Grafana 8.2.1 and 7.5.11.

(kotori-0-26-11)=

## 2021-07-30 0.26.11

### Added

- **Grafana:** Add compatibility with Grafana 8.

(kotori-0-26-10)=

## 2021-07-29 0.26.10

### Added

- **MongoDB:** Add possibility to adjust MongoDB URI in configuration file.

### Fixed

- **Packaging:** Fix and improve package building.

(kotori-0-26-9)=

## 2021-07-28 0.26.9

### Changed

- **CI:** Add testing against Python 3.9.
- **CI:** Run tests against different versions of Mosquitto, InfluxDB and
  Grafana.
- **CI:** Stop running tests for Python 3.5 on CI.
- **QA:** Improve tests on HTTP API for data acquisition.

(kotori-0-26-8)=

## 2021-07-27 0.26.8

### Fixed

- **HTTP:** Fixed HTTP data acquisition once more.

(kotori-0-26-7)=

## 2021-07-26 0.26.7

### Changed

- **Documentation:** Improve documentation setup.

### Fixed

- **Hiveeyes:** Fixed Hiveeyes vendor application.
- **HTTP:** Fixed HTTP data acquisition.
- **Luftdaten:** Fixed Luftdaten vendor application.

(kotori-0-26-6)=

## 2021-02-17 0.26.6

### Changed

- **Python:** Adjust `numpy` dependency once more to aid installation on
  `arm32v7` and `arm64v8`.

(kotori-0-26-5)=

## 2021-02-16 0.26.5

### Changed

- **Python:** Further relax constraints on `tables` and `netCDF4` dependencies.

(kotori-0-26-4)=

## 2021-02-16 0.26.4

### Changed

- **Python:** Further relax constraints on `cryptography` and `scipy`
  dependencies.

(kotori-0-26-3)=

## 2021-02-14 0.26.3

### Changed

- **Python:** Relax constraint on `bokeh` dependency to aid installation on
  Python 3.5 / Debian "stretch".

(kotori-0-26-2)=

## 2021-02-14 0.26.2

### Changed

- **Python:** Relax constraint on `matplotlib` dependency to aid installation on
  Python 3.5 / Debian "stretch".

(kotori-0-26-1)=

## 2021-02-14 0.26.1

### Added

- **Python:** Add support for Python 3.5 / Debian stretch.

(kotori-0-26-0)=

## 2021-02-10 0.26.0

### Changed

- **Grafana:** Address compatibility with Grafana 7.4.0.
- **Grafana:** Improve logging for Grafana Api Client.
- **Packaging:** Overhaul package building.

### Fixed

- **Core:** Fix error logging after migration to Python 3.
- **Core:** Fix logging when running under pytest with "--capture=no".

(kotori-0-25-0)=

## 2021-01-18 0.25.0

### Added

- **Airrohr:** Add decoder for message payloads from Airrohr devices.
- **Clients:** Add basic data export example for Arduino/HTTP.
- **InfluxDB:** Add `pool_size` option to `[influxdb]` configuration section.
  Thanks, @adrianlzt!
- **MQTT:** Add "lan" strategy and "basic" application This implements a flat
  MQTT topic namespace for simplifying addressing and getting started
  documentation.
- **Packaging:** Add packaging for Ubuntu 18 Bionic Beaver.
- **Tasmota:** Honor "Time" field submitted by devices running Tasmota.
- **Tasmota:** Make Tasmota decoder grok double-nested payloads from Wemos
  devices.
- **Tests:** Add MQTT/Grafana integration tests.
- **Tests:** Add MQTT/HTTP integration tests for HTTP data acquisition.
- **Tests:** Add MQTT/InfluxDB integration tests.
- **Tests:** Add test covering telemetry from Homie.
- **Tests:** Add test for legacy MQTT topic suffix.
- **Tests:** Add test for publishing discrete values to MQTT.
- **Tests:** Add test for vendor "hiveeyes".
- **Tests:** Add test for WeeWX integration.
- **Tests:** Add tests covering all timestamp formats/units.
- **Tests:** Add tests covering the Tasmota decoder.
- **Tests:** Add tests for HTTP API export features.
- **Tests:** Add tests for InfluxDB tag heuristics.
- **Tests:** Add tests for publishing events using MQTT and HTTP.

### Changed

- **Core:** Refactor decoder subsystem.
- **Documentation:** Add FAQ section about {ref}`processing-tags`.
- **Documentation:** Add FAQ sections about
  {ref}`data-acquisition-in-a-nutshell`, {ref}`grafana-vs-export` and
  {ref}`weewx-mqtt-faq`.
- **Documentation:** Add {ref}`kotori-faq` section.
- **Documentation:** Improve Tasmota decoder documentation.
- **Documentation:** Update documentation, now using "Material for Sphinx"
  theme.
- **Documentation:** Update example configuration and documentation.
- **InfluxDB:** Upgrade to influxdb==5.3.0 module and fix tests.
- **Packaging:** Improve Docker image building.
- **Python:** Upgrade to Python 3.
- **Tasmota:** Updated {ref}`tasmota-decoder`, introducing a breaking change as
  the database field names emitted by the decoder changed. For example,
  `AirQuality` is now `SonoffSC.AirQuality`, `Temperature` might be called
  `DS18B20.Temperature`, and so on.

  We have been too lazy in the past. Sorry.

### Fixed

- **Core:** Fix logger.

(kotori-0-24-5)=

## 2020-03-03 0.24.5

### Changed

- **Packaging:** Adjust packaging again.

(kotori-0-24-4)=

## 2020-03-03 0.24.4

### Changed

- **Packaging:** Adjust packaging again.

(kotori-0-24-3)=

## 2020-03-03 0.24.3

### Changed

- **Packaging:** Adjust packaging again.

(kotori-0-24-2)=

## 2020-03-03 0.24.2

### Added

- **Docker:** Prepare Docker image building for operating Kotori
  <https://hub.docker.com/orgs/daqzilla>.

(kotori-0-24-1)=

## 2020-03-03 0.24.1

### Changed

- **Packaging:** Adjust packaging. Thanks, @RuiPinto96 and @Dewieinns!

(kotori-0-24-0)=

## 2020-01-15 0.24.0

### Changed

- **InfluxDB:** Interpret "latitude/longitude" fields as tags.
- **Packaging:** Adjust packaging for Debian stretch vs. buster.

(kotori-0-23-0)=

## 2020-01-10 0.23.0

### Added

- **Tasmota:** Add basic support for ingesting SENSOR telemetry data from
  devices running the Sonoff-Tasmota firmware. Thanks, Roh!
- **Tasmota:** Add support for ingesting STATE telemetry data from
  Sonoff-Tasmota devices.

### Changed

- **Core:** Improve error signalling within "boot_vendors".
- **Documentation:** Add documentation for the Sonoff-Tasmota Decoder.

### Fixed

- **Clients:** Fix Terkin telemetry client for PHP5 to PHP7. Thanks, Markus and
  Christian!
- **Development:** Fix sandbox installation.

(kotori-0-22-7)=

## 2019-02-05 0.22.7

### Changed

- **Core:** Slightly refactor ingress timestamp processing.
- **WeeWX:** Disable timestamp precision hack for WeeWX.

### Fixed

- **Core:** Fix problem with time precision detection heuristics for ingress
  timestamps. Thanks, Richard!

(kotori-0-22-6)=

## 2019-02-04 0.22.6

### Fixed

- **Core:** Fix Metastore database connection woes.

(kotori-0-22-5)=

## 2019-02-04 0.22.5

### Fixed

- **Python:** Attempt to fix dependency woes with the "idna" package.

(kotori-0-22-4)=

## 2019-02-04 0.22.4

### Changed

- **Python:** Add missing "service_identity" module Twisted complained about and
  rebalance dependencies.

### Fixed

- **HTTP:** Fix HTTP handler after upgrade to Twisted 18.9.0.

(kotori-0-22-3)=

## 2019-02-04 0.22.3

### Fixed

- **Packaging:** Fix Debian package dependencies.

(kotori-0-22-2)=

## 2019-02-04 0.22.2

### Changed

- **Documentation:** Improve documentation.

(kotori-0-22-1)=

## 2019-02-03 0.22.1

### Fixed

- **Packaging:** Fix wrong Trove classifiers in `setup.py` blocking the upload
  to PyPI.

(kotori-0-22-0)=

## 2019-02-03 0.22.0

### Added

- **Core:** Implement UNIX Epoch time precision detection heuristics for ingress
  timestamps. Thanks, wtf!
- **IO:** Add "datetime" field to list of valid timestamp fields on data
  ingress.

### Changed

- **Luftdaten:** Move Luftdatenpumpe to
  <https://github.com/hiveeyes/luftdatenpumpe>.
- **Packaging:** Use Docker for Debian package building.

### Fixed

- **IO:** Delete NaN values from ingress payload. Thanks, wtf!

(kotori-0-21-1)=

## 2018-04-09 0.21.1

### Added

- **Hiveeyes:** Add "hiveeyes" tag to all instant Grafana dashboards.
- **IO:** Add "measure" topic suffix to topic classifier to retain backwards
  compatibility.

### Changed

- **Hiveeyes:** Improve per-node Grafana dashboard re. field name
  classification.
- **IO:** Improve unicode support.
- **IO:** Warn if topic could not be classified.

### Fixed

- **Grafana:** Properly quote measurement names for annotations in JSON
  templates.

(kotori-0-21-0)=

## 2018-04-09 0.21.0

### Added

- **CLI:** Add `kotori-selftest` program, still in its infancy.
- **Firmware builder:** Add "esp_root" configuration variable to example
  configuration file.
- **Hiveeyes:** Add per-node Grafana dashboard for beekeepers. Thanks, weef!
- **Import:** Also accept the CSV field "Date" as field containing timestamp
  information.

### Changed

- **Core:** Improve component loading robustness.
- **Core:** Improve log level selection when (not) running with
  `--debug-mqtt-driver`.
- **Core:** Module namespace refactoring.
- **Documentation:** Improved documentation:

  - Add comments to MqttInfluxGrafanaService regarding ingress data enrichment
  - Use ptrace.getkotori.org for documentation media assets
  - Correct GitHub repository url
  - Add documentation about Nginx reverse proxy setup
  - Add installation instructions for macOS
- **Environment:** Switch development environment from Docker to native.
- **Grafana:** Improved Grafana dashboard builder in the context of Hiveeyes:

  - Improve Grafana dashboard builder in the context of Hiveeyes
  - Use specific Grafana folder for stuffing instant dashboards into
  - Use topology information for deriving unique dashboard id from
  - Add basic mechanisms for taming the dashboard refresh interval
  - Refactoring. Robustness. Run GrafanaManager as service. Add worker service for taming dashboard refresh intervals.
  - Relocate template resources (.json files)
  - Subsystem refactoring
  - Implement sensible rules for dashboard refresh interval taming
  - Properly talk to Grafana 5: Fix compatibility with dashboards having `schemaVersion` 6 (old) vs. 16 (new)
  - Properly compute dashboard identity. Don't use the `uid` field for stable addressing as it is limited to 40 characters.
  - Allow unicode strings for dashboard names
  - Allow multiple graphing subsystems/managers for a single data acquisition channel driver
- **IO:** Improve resiliency when connecting to InfluxDB and Grafana.
- **IO:** Make MQTT client identifier more unique by adding process id.
- **Luftdaten:** Improved [luftdatenpumpe.py]:

  - Add option `--dry-run`
  - Fix filtering by station id
  - Fix access to Nominatim reverse geocoder API
  - Use "appdirs" module for computing cache location
  - Report about cache location at startup
- **Packaging:** Improve list of suggested packages to ease installing on more
  modern Debian distributions.

### Fixed

- **IO:** Fix MQTT error signalling.

(kotori-0-20-1)=

## 2017-05-05 0.20.1

### Changed

- **Documentation:** Update documentation for vendors
  {ref}`vendor-luftdaten-info` and {ref}`vendor-weewx`.

### Fixed

- **Export:** Fix raw data export.
- **Export:** Properly apply charset encoding for data export.

(kotori-0-20-0)=

## 2017-05-04 0.20.0

### Added

- **MQTT:** Tap into error signalling over MQTT.

### Changed

- **Luftdaten:** Minor updates to vendor {ref}`vendor-luftdaten-info` docs & co.

### Fixed

- **Export:** Re-add export/influx.py lost during refactoring.
- **InfluxDB:** Fix InfluxDB UDP data acquisition.

(kotori-0-19-1)=

## 2017-05-03 0.19.1

### Fixed

- **Import:** Fix regression re. CSV data acquisition.

(kotori-0-19-0)=

## 2017-04-25 0.19.0

### Changed

- **Luftdaten:** Updated documentation.
- **Luftdaten:** Updated Grafana dashboard "grafana-by-location.json". Thanks,
  Richard!

### Fixed

- **Core:** Fix data convergence re. `time` field.

(kotori-0-18-2)=

## 2017-04-24 0.18.2

### Changed

- **InfluxDB:** Attempt to improve InfluxDB write performance by using UDP
  protocol for vendor {ref}`vendor-luftdaten-info`.

(kotori-0-18-1)=

## 2017-04-24 0.18.1

### Changed

- **InfluxDB:** Attempt to improve InfluxDB write performance.
- **Luftdatenpumpe:** Configure Nominatim cache directory conditionally.

### Fixed

- **Core:** Fix variable naming, references, data conversion and exception
  handling.

(kotori-0-18-0)=

## 2017-04-24 0.18.0

### Added

- **Luftdaten:** Added geospatial data acquisition capabilities.
- **Luftdaten:** Added `LuftdatenGrafanaManager` for provisioning appropriate
  Grafana dashboards.

### Changed

- **InfluxDB:** Improve InfluxDB database creation behaviour.
- **Luftdatenpumpe:** Improved [luftdatenpumpe.py]:

  - Generic commandline interface
  - Caching for Nominatim responses
  - Appropriate timestamp mungling
  - Documentation

(kotori-0-17-0)=

## 2017-04-21 0.17.0

### Changed

- **Firmware builder:** Improved {ref}`firmware-builder`:

  - Don't pull **all** build parameters into the artefact filename
    as this might raise `OSError: [Errno 63] File name too long`.
  - Automatically derive "MQTT_TOPIC" from telemetry channel address information
  - Update firmware builder configuration for vendor {ref}`vendor-hiveeyes`

(kotori-0-16-0)=

## 2017-04-19 0.16.0

### Added

- **Core:** Make transaction logging interval configurable, default to 60
  seconds to reduce log traffic significantly.
- **Firmware builder:** Add support for architecture "ESP" to
  {ref}`firmware-builder`.
- **Luftdatenpumpe:** Add standalone program [luftdatenpumpe.py] to request data
  from
  [live data API of luftdaten.info](https://api.luftdaten.info/static/v1/data.json),
  enrich geospatial information and publish to MQTT bus. Thanks, Richard!
- **WeeWX:** Add vendor {ref}`vendor-weewx`: Tune MQTT data acquisition to
  support the [weeWX] weather station software. Thanks, Jan!

### Changed

- **Core:** Improve error logging in bootstrapping phase.
- **Luftdaten:** Add documentation and configuration for vendor
  {ref}`vendor-luftdaten-info`. Thanks again, Richard!
- **Python:** Make Kotori run even without having `pandas` installed (w/o
  `export` extras).

### Fixed

- **Firmware builder:** Fix HTTP routing for {ref}`firmware-builder`.
- **Python:** Fix python module dependency woes re. OpenSSL on Darwin vs. Linux.

(kotori-0-15-0)=

## 2017-03-29 0.15.0

### Added

- **Import:** Add CSV convenience for importing data from
  <http://archive.luftdaten.info/>.

### Fixed

- **Import:** Fix CSV import exception handling.

(kotori-0-14-3)=

## 2017-03-22 0.14.3

### Fixed

- **MQTT:** Properly use MQTT authentication also when publishing MQTT messages
  received via HTTP.

(kotori-0-14-2)=

## 2017-03-22 0.14.2

### Fixed

- **Packaging:** Fix setup.py again.

(kotori-0-14-1)=

## 2017-03-22 0.14.1

### Fixed

- **Packaging:** Fix setup.py.

(kotori-0-14-0)=

## 2017-03-21 0.14.0

### Added

- **MQTT:** Connect to the MQTT broker with authentication (default:
  kotori/kotori) to be able to apply Mosquitto ACLs to distinct MQTT topics.
  Thanks, Alex!

(kotori-0-13-0)=

## 2017-03-20 0.13.0

### Changed

- **Core:** Concurrency improvements: Don’t use the main reactor thread for MQTT
  message processing, use a different thread pool instead.

(kotori-0-12-3)=

## 2017-03-20 0.12.3

### Changed

- **Python:** Ubuntu 16.04 compatibility: Nail some more Python dependency
  modules. Thanks, Alex!

(kotori-0-12-2)=

## 2017-03-20 0.12.2

### Changed

- **Python:** Work on Ubuntu 16.04 compatibility: Nail some more Python
  dependency modules.

(kotori-0-12-1)=

## 2017-03-20 0.12.1

### Added

- **Python:** Add Python dependency `python-dateutil`.

(kotori-0-12-0)=

## 2017-03-16 0.12.0

### Added

- **Homie:** Tap into data transmission from [Homie]-based sensor nodes for
  ESP8266 (e.g. [node-wifi-mqtt-homie.ino]). See also {ref}`json-homie`. Thanks,
  Alex!

(kotori-0-11-5)=

## 2017-03-16 0.11.5

### Added

- **Import:** Prepared CSV import of <http://archive.luftdaten.info/>. Thanks,
  Richard!

  - Allow semicolon (`;`) as separator for CSV import
  - Allow CSV field `timestamp` as alias for datetime

### Changed

- **Packaging:** Publish Grafana v4.2.0-beta1 debian packages to package
  repository, see {ref}`foundation-packages` and {ref}`setup-debian`.

### Fixed

- **Python:** Fix SSL runtime dependency woes
  `AttributeError: 'module' object has no attribute 'OP_NO_TLSv1_1'` with
  Twisted-17.1.0 vs. python-openssl vs. pyOpenSSL. Thanks, Matthias!

(kotori-0-11-4)=

## 2017-02-12 0.11.4

### Fixed

- **HTTP:** Don’t always send http responses as text/plain.
- **MongoDB:** Catch MongoDB database errors, log and respond appropriately.

(kotori-0-11-3)=

## 2017-02-12 0.11.3

### Changed

- **Python:** Upgrade some Python modules.

(kotori-0-11-2)=

## 2017-02-12 0.11.2

### Fixed

- **Hiveeyes:** Fix Grafana dashboard builder for vendor {ref}`vendor-hiveeyes`.

(kotori-0-11-1)=

## 2017-02-01 0.11.1

### Fixed

- **Export:** Fix addressing with relative timestamp, e.g.
  /data.txt?from=now-30d as well as proper handling of `include` and `exclude`
  url parameters.

(kotori-0-11-0)=

## 2017-01-31 0.11.0

### Added

- **DAQ:** Accept timestamp field `time` from sensor readings.
- **HTTP:** Add API endpoints and routing for creating timeseries annotations.
- **HTTP:** Add data acquisition channel using CSV over HTTP for single and bulk
  readings.
- **MQTT:** Start introducing
  {ref}`MQTT content type signalling <hiveeyes:topology-spec-0.2>`.

### Changed

- **Core:** Improve logging.
- **Core:** Refactor data transformation machinery subsystems.
- **Documentation:** Improve documentation.
- **Grafana:** Improved Grafana dashboard builder subsystem:

  - Improve robustness
  - Add new fields to existing panels on demand. Thanks, Smilie!
  - Improve panel generator for vendor {ref}`vendor-hiveeyes`
- **Grafana:** Verify compatibility against Grafana 4.1.1, see also:

  - <https://grafana.com/blog/2016/12/12/grafana-4.0-stable-release/>
  - <https://web.archive.org/web/20190331043137/http://docs.grafana.org/guides/whats-new-in-v4/>
  - <https://web.archive.org/web/20190331043137/http://docs.grafana.org/guides/whats-new-in-v4-1/>
  - <https://github.com/grafana/grafana/blob/v4.6.5/CHANGELOG.md#411-2017-01-11>
- **HTTP:** Get rid of `/bus/mqtt` in URI for HTTP API.
- **HTTP:** Improve HTTP ingress channel performance, use appropriate worker
  threading.
- **Import:** Make CSV import format compatible with data from Open Hive and
  Beelogger. Cheers Clemens and Markus!
- **InfluxDB:** Run `CREATE DATABASE` only once to improve performance.
- **InfluxDB:** Verify compatibility against InfluxDB 1.1.1, see also:

  - <https://archive.docs.influxdata.com/influxdb/v1.1/administration/differences/>
  - <https://github.com/influxdata/influxdb/blob/v1.8.10/CHANGELOG.md#v111-2016-12-06>
- **MQTT:** Delegate MQTT message processing to separate thread.
- **Packaging:** Add `mongod` as Debian package dependency, required for CSV
  acquisition support.

### Removed

- **InfluxDB:** Drop support for InfluxDB 0.8.

(kotori-0-10-10)=

## 2016-10-31 0.10.10

### Changed

- **Documentation:** Improve documentation.
- **Documentation:** Update Git repository url for hacking on Kotori.

### Fixed

- **MQTT:** Fix receiving discrete measurements via MQTT. Thanks Karsten and
  Clemens!
- **Packaging:** Fix Debian package re. superfluous `local` folder containing a
  redundant Python virtualenv. Thanks Smilie!

(kotori-0-10-9)=

## 2016-07-12 0.10.9

### Added

- **Export:** Add export format ".tsv" (text/tab-separated-values).

### Changed

- **Documentation:** Documentation updates, add system diagrams to vendor
  {ref}`vendor-hiveeyes`.
- **Export:** Export csv and json data with ISO format timestamps to satisfy
  dygraphs rendering in Firefox.
- **Export:** Improve Vega asset loading: Use https resources, better safe than
  sorry.
- **HTTP:** Improve robustness of http api parameter evaluation and passing.

### Fixed

- **Export:** Don't add "pad=true" or "backfill=true" when "interpolate=true"
  parameter was obtained from URL.

## 2016-07-10 0.10.7

### Changed

- **Documentation:** Update documentation.
- **Packaging:** Rebuild without having "ggplot" installed on the build host.

## 2016-07-10 0.10.6

### Added

- **Export:** Add export parameters "exclude", "include", "interpolate" and
  "sorted".

### Changed

- **Documentation:** Add license to documentation.

### Fixed

- **Core:** Fix data routing and processing.
- **Export:** Fix timeseries plotting by using `pad` and `backfill`
  appropriately.
- **Firmware builder:** Quick hack for making {ref}`firmware-builder` endpoint
  not convert numeric values to floats.
- **Packaging:** Packaging fixes.

(kotori-0-10-5)=

## 2016-07-05 0.10.5

### Fixed

- **Packaging:** Attempt to fix huge dependency chain when installing with
  --install-recommends --install-suggests.

## 2016-07-05 0.10.4

### Fixed

- **Packaging:** Fix missing runtime dependency "simplejson" (required by
  cornice).

## 2016-07-02 0.10.3

### Changed

- **Export:** Improve ggplot rendering context, add font for rendering xkcd
  theme.
- **Export:** Use matplotlib `agg` backend.
- **Python:** Upgrade to pandas 0.18.1.

## 2016-07-02 0.10.2

### Changed

- **Packaging:** Depend on more distribution packages to reduce package size.

### Removed

- **Packaging:** Remove Python dependency on crossbar, can be installed through
  `pip install crossbar==0.13.0`.

### Fixed

- **HTTP:** Honor https scheme in reverse proxy setups.

## 2016-07-01 0.10.1

### Added

- **Export:** Add "exclude" parameter to HTTP API for mitigating scaling/outlier
  problems when plotting.

### Changed

- **Export:** Always emit lowercase values from
  `WanBusStrategy.sanitize_db_identifier()`.

### Fixed

- **Export:** Fix "Excel worksheet name must be \<= 31 chars." by introducing
  "compact" title.
- **Export:** When querying InfluxDB, quote table name (series/measurement) if
  identifier starts with a numeric value.
- **Packaging:** Fix Debian runtime dependencies.

(kotori-0-10-0)=

## 2016-06-29 0.10.0

### Added

- **Export:** Added flexible InfluxDB data export and plotting machinery through
  HTTP, see {ref}`data-export` and {ref}`http-api-export`.

### Changed

- **Documentation:** Documented the background and configuration of the
  {ref}`firmware-builder`.

(kotori-0-9-0)=

## 2016-06-17 0.9.0

### Added

- **Firmware builder:** Add {ref}`firmware-builder` for automated builds of
  Arduino projects for vendor {ref}`vendor-hiveeyes`.

(kotori-0-8-0)=

## 2016-06-06 0.8.0

### Added

- **Clients:** Add Terkin PHP, a HTTP API library for {ref}`daq-php`, supports
  PHP5 and PHP4.
- **Forwarders:** Add HTTP-to-MQTT protocol forwarder component, see
  {ref}`forward-http-to-mqtt`.

### Changed

- **Configuration:** Relocate configuration blueprints in etc/examples.
- **Documentation:** Add a whole section about {ref}`data-acquisition` to the
  handbook providing a tour around the different ways to transmit telemetry
  data. This is Terkin in the belly of Kotori.
- **Documentation:** Add licenses AGPL 3.0 and EUPL 1.2.
- **Documentation:** Add {ref}`mosquitto-on-osx`.
- **Documentation:** Add {ref}`sawtooth-signal`.
- **Documentation:** Improve {ref}`application-mqttkit`.
- **Documentation:** Improve: Software releasing, package building and
  publishing. Both amd64 and armhf. See {ref}`kotori-release`,
  {ref}`kotori-build` and {ref}`setup-debian`.
- **Documentation:** Improve: {ref}`getting-started`, {ref}`vendor-hiveeyes` and
  {ref}`setup-arch-linux`.
- **Documentation:** Start {ref}`grafana-handbook` and {ref}`kotori-handbook`
  with appropriate clients.
- **Documentation:** Various improvements across the board.

### Fixed

- **Grafana:** Update default credentials for Grafana 3.x compatibility
  (admin/admin).
- **HTTP:** Start HTTP server service only once, even when having multiple
  HTTP-to-X forwarders defined.

(kotori-0-7-1)=

## 2016-05-22 0.7.1

### Changed

- **Grafana:** Update default credentials for Grafana 3.x in Kotori
  configuration (admin/admin).

## 2016-05-22 0.7.0

### Added

- **Core:** Add composite application completely declared by configuration
  settings.
- **Core:** Add *MqttKitApplication*, a generic application modeled after and
  using the {ref}`vendor-hiveeyes` vendor infrastructure.
- **Core:** Introduce concept of "applications", which are native Twisted
  services and can be bootstrapped by defining them in the configuration file.
- **Core:** Introduce service-in-service infrastructure.
- **MQTT:** Add *PahoMqttAdapter*: Migrate from [twisted-mqtt] to the *Eclipse
  Paho MQTT Python client library* [paho-mqtt], to enable running more than one
  MQTT adapter instance.

### Changed

- **Core:** Adapt {ref}`vendor-hydro2motion` and {ref}`vendor-lst` to
  infrastructure changes.
- **Core:** Improve configuration, logging, debugging and documentation.
- **Core:** Improve internal settings handling and application bootstrapping.
- **Core:** Overhaul configuration subsystem.
- **Core:** Refactor into generic Twisted service *MqttInfluxGrafanaService*,
  then implement the {ref}`vendor-hiveeyes` vendor application on top of it.
- **Documentation:** Add CSS3 Hexagon Buttons 1.0.1 and more static assets.
- **Documentation:** Add Entypo pictograms by Daniel Bruce.
- **Documentation:** Document how to {ref}`run-on-pypy`.
- **Documentation:** Improve documentation at {ref}`kotori-about` and
  {ref}`kotori-readme`.
- **Grafana:** Improve Grafana gracefulness when finding a corrupt panel.
- **Grafana:** Make default Grafana panel not use `steppedLines: true`, smooth
  lines are more beautiful when displaying sine curves.
- **Hiveeyes:** Integrate and absorb communication style and subsystems of
  {ref}`vendor-hiveeyes`/{ref}`beradio` into core.
- **LST:** Improve command line tooling per `lst-message <channel> info`:
  Display common information about a data channel like the configuration object
  and the names of all structs.
- **LST:** Improve logging and debugging.
- **LST:** Optionally put legend on the right hand side of the graph.
- **MQTT:** Try to reconnect to MQTT broker in interval if initial connection
  fails.
- **Packaging:** Add license, improve packaging and package publishing.
- **Python:** Upgrade libraries Twisted, autobahn, crossbar, msgpack and
  influxdb.

## 2016-03-27 0.6.0

### Added

- **Hiveeyes:** accept single values on mqtt topic.
- **LST:** add project "proptest".

### Changed

- **Documentation:** Documentation refactoring and improvements.
- **Documentation:** documentation updates.
- **Hiveeyes:** don’t put global realm `hiveeyes` into Grafana dashboard name.
- **Hiveeyes:** improve configuration file `hiveeyes.ini` and logging.
- **Hiveeyes:** improve Grafana panel automation.
- **Hiveeyes:** tune the default Grafana dashboard and panel.
- **Packaging:** Modularize python dependencies into extra features.
- **Packaging:** Used FPM for Debian packaging:

  - Read designated package version from setup.py
  - Use virtualenv-tools for relocating virtualenvs
  - Add systemd service configuration file

### Fixed

- **Hiveeyes:** fix Grafana panel creation re. Grafana 2.6.0 compatibility,
  Grafana 2.1.3 still works though.
- **Hiveeyes:** fix Grafana panel creation re. InfluxDB select expression.
- **LST:** resolve collision on parsed C header files when using identical
  filenames for different channels.

## 2015-11-26 0.5.1

### Changed

- **Configuration:** overhaul configuration files, activate `hydro2motion`
  channel with vendor {ref}`vendor-lst`.
- **LST:** improve documentation.

### Fixed

- **Hydro2Motion:** fix hydro2motion re. database authentication.

## 2015-11-26 0.5.0

### Added

- **LST:** add `lst-message list-channels` command.
- **LST:** add sattracker application.
- **LST:** apply transformation rules before publishing to software bus.
- **LST:** parse transformation rules from source code annotation.
- **LST:** show `average` column in Grafana.

### Changed

- **LST:** augment c source file before compilation re. `#include "mbed.h"` vs.
  `#include "stdint.h"`.
- **LST:** explicitly convert values to float when evaluating SymPy expressions.
- **LST:** flexible compiler detection re. Linux vs. Mac OSX (MacPorts).
- **LST:** generalize h2m-message and sattracker-message into lst-message.
- **LST:** improve error handling when using interactive commands.
- **LST:** nasty hack to get proper struct initializer data from CParser
  results.
- **LST:** refactor configuration mechanics.
- **LST:** rename `etc/lst-h2m.ini` to `etc/lst.ini`.
- **LST:** specify configuration file via KOTORI_CONFIG environment variable.
- **LST:** upgrade to python influxdb-2.10.0.
- **LST:** wording: change `application` to `channel`.

### Fixed

- **InfluxDB:** prevent float\<->integer casting errors by converting all
  numerical values to float.
- **LST:** fix grafana dashboard update when having no panels.
- **LST:** fix WAMP serialization error when publishing binary data (e.g. "char
  0x9c") by using MsgPack serialization.

(v0-4-0)=

## 2015-11-20 0.4.0

### Added

- **Grafana:** add more details to Grafana dashboard panels.
- **LST:** add basic udp message sender in c++ based on h2m struct definitions.
- **LST:** add command line entrypoint `h2m-message` with `decode` and `info`
  actions.
- **LST:** add infrastructure for parsing schema mappings from c/c++ header
  files based on pyclibrary.
- **LST:** add struct definitions of h2m project.
- **LST:** automatic Grafana dashboard- and panel creation.
- **LST:** implement `h2m-message send`.
- **LST:** instantiate structs from compiled c/c++ header files/libraries.
- **LST:** introduce struct registry for bookkeeping and runtime dispatching.
- **LST:** lst main application component: receive, decode and store binary
  messages.
- **Packaging:** add release and documentation infrastructure through Makefile
  targets.

### Changed

- **Documentation:** add initial docs about lst/h2m spikes.
- **InfluxDB:** use nanosecond time precision with InfluxDB.
- **LST:** decouple lst/h2m specific struct registry behavior based on ID
  attribute.
- **LST:** generalize c library adapter, multi-project capabilities for vendor
  lst.
- **LST:** honour struct field order in Grafana.
- **LST:** improve error messages `h2m-message send/decode`.

### Fixed

- **Hiveeyes:** fix panel generation for vendor hiveeyes.
- **LST:** make message receiving actually work in dry-dock, improve
  pretty-printing.
- **LST:** properly tweak "h2m_structs.h" to be grokked by patched pyclibrary.

(kotori-0-3-2)=

## 2015-11-06 0.3.2

### Added

- **Grafana:** Added Grafana datasource and dashboard automation.
- **Hiveeyes:** receive messages via MQTT and store data points into InfluxDB.
- **Hiveeyes:** receive telemetry data from BERadio.
- **Storage:** add support for InfluxDB 0.9.
- **UI:** add foundation for page transitions from codrops.
- **UI:** add frontend foundation based on Pyramid web framework.
- **UI:** add jQuery, Bootstrap, Fontawesome, html5shiv and respond.js.
- **UI:** add material design for bootstrap.
- **UI:** add modernizr and underscore.
- **UI:** add pages with page transitions, about content, etc.
- **UI:** add prototype html based on SB Admin 2 bootstrap template.

### Changed

- **Configuration:** use configuration file instead of hardcoded configuration
  values.
- **Core:** improve logging.
- **Core:** refactor project layout.
- **HTTP:** cache really static resources longer than volatile ones.
- **Hydro2Motion:** refactor hydro2motion code.
- **Python:** upgrade foundation libraries: Twisted, Autobahn, Crossbar.
- **Storage:** minor tweaks to enable influxdb database authentication.

### Fixed

- **Grafana:** Sort "collect_fields" result before passing to grafana manager.

## 2015-05-21 0.2.2

### Changed

- **Hydro2Motion:** Applied production improvements from May 2015 in Rotterdam.

## 2015-05-01 0.2.1

### Added

- **UI:** add lat long conversion.

### Changed

- **Backend:** process complete Fuelcell telemetry data package.
- **Backend:** use InfluxDB on localhost.
- **UI:** set map position to Munich.

## 2015-04-24 0.2.0

### Added

- **Backend:** add database adapter for InfluxDB and some documentation along
  the lines.
- **Backend:** add mongodb adapter.
- **Backend:** store latitude and longitude into databases.
- **Backend:** store telemetry data to sqlite database.
- **Sensors:** add temp sensor.
- **UI:** add cbuffer.js.
- **UI:** add d3 and rickshaw.
- **UI:** add leaflet map.
- **UI:** add marker to leaflet widget.
- **UI:** add timeseries prototype.

### Changed

- **Backend:** more convenient default setting: listen on all interfaces.
- **Documentation:** improve documentation.
- **Middleware:** disable heartbeat.
- **Middleware:** reduce lag because of debug messages.
- **UI:** be graceful to old wire format for telemetry data.
- **UI:** mapview: let the marker follow the position (map.panTo), but disable
  it.
- **UI:** use ringbuffer for telemetry data.

### Fixed

- **UI:** fix image baseurl for leaflet.js.

## 2015-03-18 0.1.1

### Added

- **Backend:** add udp adapter.
- **UI:** add bootstrap-editable css.
- **UI/Backend:** add persistent configuration store.

### Changed

- **Core:** namespace refactoring from ilaundry.node to kotori.node.
- **UI:** partial upgrade to autobahn 0.10.1.
- **UI:** upgrade javascript libraries to autobahn 0.10.1, add crossbar
  configuration.

## 2014-01-21 0.1.0

### Added

- **UI:** button for toggling operator presence.
- **UI:** indicate motion activity from node.
- **UI:** indicate node online/offline state.
- **UI:** indicate privacy mode.

### Changed

- **Ether:** refactored node registration, send hostname along.
- **Node:** mplayer user-agent hack for correctly spelling umlauts.
- **Node:** reactivate heartbeat.
- **UI:** layout refactoring, display more details.

## 2014-01-13 0.0.4

### Added

- **UI:** introduce Bootstrap, jQuery, underscore, etc.

### Changed

- **UI:** reflect multinode capabilities.

## 2014-01-13 0.0.3

### Added

- **Core:** first feature set on top of Adafruit_BBIO.GPIO.
- **Core:** single-daemon mode.

### Changed

- **Core:** modularized into three components: master, node, web.

## 2014-01-05 0.0.2

### Added

- **Core:** Multiple nodes for real [NodeRegistry].

## 2014-01-05 0.0.1

### Added

- **iLaundry:** Basic HTML Dashboard GUI for sending text messages.
- **iLaundry:** Communication infrastructure on top of Autobahn using PubSub.
- **iLaundry:** Text-to-speech on top of Google Translate TTS.
- **iLaundry:** Two daemons: master service and node service.
