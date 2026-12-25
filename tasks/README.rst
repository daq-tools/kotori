#############
Project tasks
#############


************
Introduction
************

This directory contains common tasks used for project maintenance. Mostly, it
contains tasks related to release package and image building.

To get an overview about the implemented tasks, invoke::

    invoke --list


*********
Packaging
*********

Tasks for building distribution packages using Docker. Building packages is a
two-stage process:

1. Build Docker baseline images.
2. Build distribution packages using those baseline images.

OCI container images are built and published separately, see ``release/oci``
and ``.github/workflows/release-oci.yml``.
