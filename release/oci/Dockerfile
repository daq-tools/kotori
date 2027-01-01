# syntax=docker/dockerfile:1

# Use BuildKit's build-time cache mounts, it makes a huge difference on rebuilds.
# - https://vsupalov.com/buildkit-cache-mount-dockerfile/
# - https://github.com/FernandoMiguel/Buildkit#mounttypecache

# Stage 1: Build wheel package
FROM registry.access.redhat.com/ubi10/python-314-minimal:latest AS build

# Configure operating system.
ENV TERM=linux

# Enable concurrent multi-arch builds.
# https://github.com/docker/buildx/issues/549#issuecomment-1788297892
ARG TARGETPLATFORM
ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT

# The UBI Python image defaults to UID 1001; switch to root for installation.
USER root

# Install Git, needed for `versioningit`.
RUN microdnf install -y git \
    && microdnf clean all

# Provide sources.
ARG BUILD=/usr/src
COPY . ${BUILD}

# Build package.
RUN pip install build
RUN python -m build --wheel --outdir ${BUILD}/dist ${BUILD}


FROM registry.access.redhat.com/ubi10/python-314-minimal:latest AS package

# Guidelines that have been followed.
# - https://hynek.me/articles/docker-uv/

LABEL org.opencontainers.image.source="https://github.com/daq-tools/kotori" \
      org.opencontainers.image.title="Kotori (full)" \
      org.opencontainers.image.description="Kotori data acquisition, processing, and graphing toolkit" \
      org.opencontainers.image.licenses="AGPL-3.0-or-later OR EUPL-1.2"

# Configure operating system.
ENV TERM=linux

# Enable concurrent multi-arch builds.
# https://github.com/docker/buildx/issues/549#issuecomment-1788297892
ARG TARGETPLATFORM
ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT

# The UBI Python image defaults to UID 1001; switch to root for installation.
USER root

# Install the `uv` package manager.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Configure build environment.
# - Tell uv to byte-compile packages for faster application startups.
# - Silence uv complaining about not being able to use hard links.
# - Prevent uv from accidentally downloading isolated Python builds.
# - Install packages into the Python environment provided by the UBI image.
ENV UV_COMPILE_BYTECODE=true
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=never
ENV UV_PYTHON=/opt/app-root/bin/python

# Provide wheel package.
ARG BUILD=/usr/src
COPY --from=build ${BUILD}/dist/*.whl /tmp

# Provide dependency overrides for known vulnerabilities.
COPY release/oci/requirements-overrides.txt /tmp/requirements-overrides.txt

# Copy `selftest.sh` to the image.
COPY release/oci/selftest.sh /usr/local/bin
RUN chmod +x /usr/local/bin/selftest.sh

# Install package, then remove build-time tooling from the runtime image.
RUN \
    --mount=type=cache,id=uv-ubi-${TARGETARCH}${TARGETVARIANT},target=/opt/app-root/src/.cache/uv \
    true \
    && WHEEL="$(ls /tmp/kotori-*.whl)" \
    && uv pip install --python /opt/app-root/bin/python --upgrade --find-links /tmp \
        --overrides /tmp/requirements-overrides.txt \
        "kotori[full] @ file://${WHEEL}" \
    && uv pip uninstall --python /opt/app-root/bin/python pip \
    && rm -rf /opt/app-root/lib64/python3.*/site-packages/pip* \
        /opt/app-root/bin/pip* \
        /usr/lib64/python3.*/ensurepip \
        /usr/local/bin/uv \
        /tmp/kotori-*.whl /tmp/requirements-overrides.txt /tmp/uv-*.lock

# Run as the unprivileged user provided by the UBI Python image.
USER 1001

# Expose the default Kotori HTTP port.
EXPOSE 24642

# Ready.
ENTRYPOINT ["kotori"]
