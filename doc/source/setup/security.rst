#######################
Secure the installation
#######################


Close ports
===========

CrateDB
-------

Native CrateDB installations bind to loopback addresses by default using
``network.host: _local_``. For a single-host deployment, keep this setting; if
you changed it, restore it in ``crate.yml`` and restart CrateDB::

    network.host: _local_

::

    systemctl restart crate

For multi-node clusters and container deployments, do not set ``network.host`` to
``_local_``: remote nodes and other containers, such as Kotori and Grafana in the
Docker setup, must still be able to reach CrateDB. Keep a cluster- or
container-reachable address and restrict client access to the HTTP and PostgreSQL
ports (4200 and 5432) using network policies, firewall rules, or an authenticating
reverse proxy instead.

InfluxDB
--------

/etc/influxdb/influxdb.conf::

    # Bind address to use for the RPC service for backup and restore.
    bind-address = "localhost:8088"

    [http]
    # The bind address used by the HTTP service.
    bind-address = "localhost:8086"

::

    systemctl restart influxdb


Grafana
-------

/etc/grafana/grafana.ini::

    http_addr = localhost

::

    systemctl restart grafana-server



Enable authentication
=====================

CrateDB
-------

CrateDB's stock ``crate.yml`` enables host-based authentication. If you disabled it,
enable password authentication in ``crate.yml``. The built-in ``crate`` superuser
cannot have a password set, so keep a local administrator trust entry before the
password rule::

    auth:
      host_based:
        enabled: true
        config:
          0:
            user: crate
            address: 127.0.0.1
            method: trust
          1:
            method: password

Restrict the administrator ``address`` to the host from which administrators connect.
If CrateDB is exposed through a reverse proxy on the same host, proxy authentication
alone is not sufficient: the proxy must block requests for user ``crate`` from
non-administrators, or all proxied traffic must be isolated from the loopback trust
path. Otherwise, any authenticated proxy user can request ``crate`` and reach the
trust entry as superuser.

Create an application user with a password, and grant the required privileges::

    CREATE USER kotori WITH (password = 'secret');

Use these credentials when connecting Kotori to CrateDB. If an existing Grafana
CrateDB data source still uses the default ``crate`` user or old credentials, update
it to use the application credentials as well; Kotori does not update existing data
sources automatically.

Restart CrateDB so the authentication configuration takes effect::

    systemctl restart crate

.. seealso::

    - `CrateDB docs: Host-Based Authentication <https://cratedb.com/docs/crate/reference/en/latest/admin/auth/hba.html>`_
    - `CrateDB docs: Authentication methods <https://cratedb.com/docs/crate/reference/en/latest/admin/auth/methods.html>`_
    - `CrateDB docs: CREATE USER <https://cratedb.com/docs/crate/reference/en/latest/sql/statements/create-user.html>`_

InfluxDB
--------
Purpose: Enable auth-only access to InfluxDB.

.. highlight:: bash

#. Create admin user::

    $ curl --silent --get 'http://kotori.example.org:8086/query?pretty=true' --user root:root --data-urlencode 'q=CREATE USER admin WITH PASSWORD 'admin' WITH ALL PRIVILEGES'

.. highlight:: ini

#. Enable authentication by setting the ``auth-enabled`` option to true in the ``[http]`` section of the configuration file::

    [http]
    # ...
    auth-enabled = true
    # ...

.. seealso::

    - `InfluxDB docs: Set up authentication <https://docs.influxdata.com/influxdb/v1.8/administration/authentication_and_authorization/>`_
    - :ref:`influxdb-handbook`
