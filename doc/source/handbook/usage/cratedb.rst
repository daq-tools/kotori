.. include:: ../../_resources.rst

.. _cratedb-handbook:

################
CrateDB handbook
################

This section of the documentation will give you a short and concise summary about
how to operate CrateDB, and how to use it.

Unless we have more to report here, please refer to the upstream documentation.

- `Installing CrateDB`_
- `Using CrateDB`_
- `CrateDB reference documentation`_
- `Overview of CrateDB drivers and adapters`_
- `Overview of CrateDB integration tutorials`_

The most easy way to run CrateDB on your workstation for evaluation purposes, is
to use Podman or Docker.

::

    docker run --rm -it \
        --publish=4200:4200 --publish=5432:5432 \
        --env=CRATE_HEAP_SIZE=4g \
        docker.io/crate:6.5 -Cdiscovery.type=single-node


**********
Connecting
**********

Admin UI
========

CrateDB ships with a web-based administration interface (Admin UI), available
on port 4200 of every CrateDB node. For the local Docker example above, open
`CrateDB Admin UI`_ in your browser at:

::

    http://localhost:4200/

The Admin UI provides a SQL console, table and cluster browsers, and monitoring
views.

Crash
=====

`Crash`_ is CrateDB's command-line SQL shell. Install it using ``pipx``::

    pipx install crash

Connect to the local CrateDB instance::

    crash --hosts localhost:4200

Run a SQL statement non-interactively::

    crash --hosts localhost:4200 -c 'SELECT * FROM information_schema.tables;'

See the `CrateDB shell documentation`_ for more commands and connection options.


.. _CrateDB Admin UI: https://docs.cratedb.com/projects/crate-admin-ui/
.. _CrateDB reference documentation: https://crate.io/docs/crate/reference/
.. _CrateDB shell documentation: https://cratedb.com/docs/crate/crash/
.. _Crash: https://pypi.org/project/crash/
.. _Installing CrateDB: https://crate.io/docs/crate/tutorials/
.. _Overview of CrateDB drivers and adapters: https://community.crate.io/t/overview-of-cratedb-drivers-and-adapters/1464
.. _Overview of CrateDB integration tutorials: https://community.crate.io/t/overview-of-cratedb-integration-tutorials/1015
.. _Using CrateDB: https://crate.io/docs/crate/howtos/
