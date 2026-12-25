.. _kotori-package:
.. _kotori-build:

#########
Packaging
#########

.. highlight:: bash


*************
Prerequisites
*************

The package build system is based on `Docker`_, please read the documentation
at `Install Docker`_ how to set it up on your system.

For example, on Debian 11 (bullseye), you would install it like this::

    # Acquire package signing key.
    wget -qO - https://download.docker.com/linux/debian/gpg | apt-key add -

    # Register with package repository.
    echo "deb [arch=amd64] https://download.docker.com/linux/debian bullseye stable" > /etc/apt/sources.list.d/docker.list
    apt-get update

    # Install Docker.
    apt-get install docker-ce

After installing Docker, some additional packages are needed::

    apt-get install python3 python3-venv git make qemu-user-static binfmt-support

Then, get hold of the sources and install a minimum part of the sandbox::

    git clone https://github.com/daq-tools/kotori
    cd kotori
    make install-releasetools


***************
Baseline images
***************

Prepare baseline Docker images::

    make package-baseline-images

Optionally, prepare dependency wheel packages (most users can skip this step)::

    ./packaging/wheels/build.sh
    ./packaging/wheels/upload.sh


***************
Debian packages
***************

Build packages for all targets::

    make package-all version=0.26.6

Build individual packages for Debian and Ubuntu::

    # amd64
    make package-debian flavor=full dist=stretch arch=amd64 version=0.26.6
    make package-debian flavor=full dist=buster arch=amd64 version=0.26.6
    make package-debian flavor=full dist=bionic arch=amd64 version=0.26.6

    # arm64v8
    make package-debian flavor=standard dist=stretch arch=arm64v8 version=0.26.6
    make package-debian flavor=standard dist=buster arch=arm64v8 version=0.26.6

    # arm32v7
    make package-debian flavor=standard dist=stretch arch=arm32v7 version=0.26.6
    make package-debian flavor=standard dist=buster arch=arm32v7 version=0.26.6



**********
OCI images
**********

OCI container images are built and published to GitHub Container Registry
(GHCR) by the ``release-oci.yml`` GitHub Actions workflow. The image is
available at ``ghcr.io/daq-tools/kotori`` and includes the ``kotori[full]``
package group.

The workflow publishes images for version tags, pull requests, and nightly
builds. To build and run the image self-test locally, invoke::

    compose_file="release/oci/test.yml"
    docker compose --file "${compose_file}" build
    docker compose --file "${compose_file}" run --rm sut
    docker compose --file "${compose_file}" down --volumes --remove-orphans


***************
Troubleshooting
***************

If you are observing messages like this when building for ``arm64v8``::

    Processing triggers for libc-bin (2.31-13+deb11u2) ...
    qemu: uncaught target signal 11 (Segmentation fault) - core dumped
    Segmentation fault

you might be happy to hear that we found a solution at `Kotori issue #73`_
already: You will probably need a more recent version of
``qemu-aarch64-static``. Version 4.2.1 did not work, but version 5.0.0 did.


.. _Docker: https://docker.com/
.. _Install Docker: https://docs.docker.com/get-docker/
.. _Kotori issue #73: https://github.com/daq-tools/kotori/issues/73
