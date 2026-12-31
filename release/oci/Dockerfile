# syntax=docker/dockerfile:1

# Use BuildKit's build-time cache mounts, it makes a huge difference on rebuilds.
# - https://vsupalov.com/buildkit-cache-mount-dockerfile/
# - https://github.com/FernandoMiguel/Buildkit#mounttypecache

# Stage 1: Build wheel package
FROM python:3.14-slim-trixie AS build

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


FROM python:3.14-slim-trixie AS package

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

# Provide dependency overrides for known vulnerabilities.
COPY release/oci/requirements-overrides.txt /tmp/requirements-overrides.txt

# Copy `selftest.sh` to the image.
COPY release/oci/selftest.sh /usr/local/bin
RUN chmod +x /usr/local/bin/selftest.sh

# Install package, then remove build-time tooling from the runtime image.
RUN \
    --mount=type=cache,id=uv-${TARGETARCH}${TARGETVARIANT},target=/root/.cache/uv \
    true \
    && WHEEL="$(ls /tmp/kotori-*.whl)" \
    && uv pip install --upgrade --find-links /tmp \
        --overrides /tmp/requirements-overrides.txt \
        "kotori[full] @ file://${WHEEL}" \
    && uv pip uninstall pip \
    && rm -rf /usr/local/lib/python3.*/ensurepip \
        /usr/local/bin/uv /usr/local/bin/pip /usr/local/bin/pip3 /usr/local/bin/pip3.* \
        /tmp/kotori-*.whl /tmp/requirements-overrides.txt /tmp/uv-*.lock

# Run as a non-root user.
RUN groupadd --gid 10001 kotori \
    && useradd --uid 10001 --gid kotori \
       --home-dir /home/kotori --create-home --shell /usr/sbin/nologin kotori
USER kotori

# Expose the default Kotori HTTP port.
EXPOSE 24642

# Ready.
ENTRYPOINT ["kotori"]
