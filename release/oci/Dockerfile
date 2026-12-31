# syntax=docker/dockerfile:1

# Use BuildKit's build-time cache mounts, it makes a huge difference on rebuilds.
# - https://vsupalov.com/buildkit-cache-mount-dockerfile/
# - https://github.com/FernandoMiguel/Buildkit#mounttypecache

# Stage 1: Build wheel package
FROM python:3.15-slim-trixie AS build

# Configure operating system.
ENV DEBIAN_FRONTEND=noninteractive
ENV TERM=linux

# Enable concurrent multi-arch builds.
# https://github.com/docker/buildx/issues/549#issuecomment-1788297892
ARG TARGETPLATFORM
ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT

# Install Git, needed for `versioningit`.
RUN true \
    && apt-get update \
    && apt-get install --no-install-recommends --no-install-suggests --yes git

# Provide sources.
ARG BUILD=/usr/src
COPY . ${BUILD}

# Build package.
RUN pip install build
RUN python -m build --wheel --outdir ${BUILD}/dist ${BUILD}


FROM python:3.15-slim-trixie AS package

# Guidelines that have been followed.
# - https://hynek.me/articles/docker-uv/

LABEL org.opencontainers.image.source="https://github.com/daq-tools/kotori" \
      org.opencontainers.image.title="Kotori (full)" \
      org.opencontainers.image.description="Kotori data acquisition, processing, and graphing toolkit" \
      org.opencontainers.image.licenses="AGPL-3.0-or-later OR EUPL-1.2"

# Configure operating system.
ENV DEBIAN_FRONTEND=noninteractive
ENV TERM=linux

# Enable concurrent multi-arch builds.
# https://github.com/docker/buildx/issues/549#issuecomment-1788297892
ARG TARGETPLATFORM
ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT

# Install the `uv` package manager.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Configure build environment.
# - Tell uv to byte-compile packages for faster application startups.
# - Silence uv complaining about not being able to use hard links.
# - Prevent uv from accidentally downloading isolated Python builds.
# - Install packages into the system Python environment.
ENV UV_COMPILE_BYTECODE=true
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=never
ENV UV_SYSTEM_PYTHON=true

# Install prerequisites.
RUN --mount=type=cache,id=apt-cache-${TARGETARCH}${TARGETVARIANT},target=/var/cache/apt \
    --mount=type=cache,id=apt-lists-${TARGETARCH}${TARGETVARIANT},target=/var/lib/apt \
    true \
    && apt-get update \
    && apt-get install --no-install-recommends --no-install-suggests --yes \
        mosquitto-clients

# Provide wheel package.
ARG BUILD=/usr/src
COPY --from=build ${BUILD}/dist/*.whl /tmp

# Copy `selftest.sh` to the image.
COPY release/oci/selftest.sh /usr/local/bin
RUN chmod +x /usr/local/bin/selftest.sh

# Install package.
# Python 3.15 lacks binary wheels for some dependencies, so install a temporary
# C toolchain to build them from source, and remove it afterwards.
RUN \
    --mount=type=cache,id=apt-cache-${TARGETARCH}${TARGETVARIANT},target=/var/cache/apt \
    --mount=type=cache,id=apt-lists-${TARGETARCH}${TARGETVARIANT},target=/var/lib/apt \
    --mount=type=cache,id=uv-${TARGETARCH}${TARGETVARIANT},target=/root/.cache/uv \
    true \
    && apt-get update \
    && apt-get install --no-install-recommends --no-install-suggests --yes \
        file \
        gcc \
        libc6-dev \
        make \
    && WHEEL="$(ls /tmp/kotori-*.whl)" \
    && uv pip install --upgrade --find-links /tmp "kotori[full] @ file://${WHEEL}" \
    && apt-get purge --yes --auto-remove file gcc libc6-dev make \
    && rm -f /tmp/kotori-*.whl

# Expose the default Kotori HTTP port.
EXPOSE 24642

# Ready.
ENTRYPOINT ["kotori"]
