(kotori-package)=

(kotori-build)=

# Packaging

```{highlight} bash
```

## Prerequisites

The package build system is based on [Docker], please read the documentation
at [Install Docker] how to set it up on your system.

For example, on Debian 13 (trixie), you would install it like this:

```
# Acquire package signing key.
wget -qO - https://download.docker.com/linux/debian/gpg | apt-key add -

# Register with package repository.
echo "deb [arch=amd64] https://download.docker.com/linux/debian trixie stable" > /etc/apt/sources.list.d/docker.list
apt-get update

# Install Docker.
apt-get install docker-ce
```

After installing Docker, some additional packages are needed:

```
apt-get install python3 python3-venv git make qemu-user-static binfmt-support
```

Then, get hold of the sources and install a minimum part of the sandbox:

```
git clone https://github.com/daq-tools/kotori
cd kotori
make install-releasetools
```

## Baseline images

Prepare baseline Docker images:

```
make package-baseline-images
```

Optionally, prepare dependency wheel packages (most users can skip this step):

```
./packaging/wheels/build.sh
./packaging/wheels/upload.sh
```

## Debian packages

Build packages for all targets:

```
make package-all version=0.26.6
```

Build individual packages for Debian and Ubuntu:

```
# amd64
make package-debian flavor=full dist=forky arch=amd64 version=0.26.6
make package-debian flavor=full dist=trixie arch=amd64 version=0.26.6
make package-debian flavor=full dist=bookworm arch=amd64 version=0.26.6
make package-debian flavor=full dist=resolute arch=amd64 version=0.26.6
make package-debian flavor=full dist=noble arch=amd64 version=0.26.6

# arm64v8
make package-debian flavor=standard dist=forky arch=arm64v8 version=0.26.6
make package-debian flavor=standard dist=trixie arch=arm64v8 version=0.26.6
make package-debian flavor=standard dist=bookworm arch=arm64v8 version=0.26.6

# arm32v7
make package-debian flavor=standard dist=forky arch=arm32v7 version=0.26.6
make package-debian flavor=standard dist=trixie arch=arm32v7 version=0.26.6
make package-debian flavor=standard dist=bookworm arch=arm32v7 version=0.26.6
```

## OCI images

OCI container images are built and published to GitHub Container Registry
(GHCR), Docker Hub, and Quay by the `release-oci.yml` GitHub Actions workflow.
The image is available at `ghcr.io/daq-tools/kotori:latest`,
`docker.io/daqzilla/kotori:latest`, and `quay.io/daq-tools/kotori:latest`, and
includes the `kotori[full]` package group.

Publishing to GHCR uses the workflow `GITHUB_TOKEN`. Publishing to Docker Hub
uses the organization-level GitHub Actions secrets `DOCKERHUB_USERNAME` and
`DOCKERHUB_TOKEN`, configured in the `daq-tools` organization and shared with
this repository. Set `DOCKERHUB_TOKEN` to a Docker Hub access token with read
and write permissions. Docker Hub does not support GitHub OIDC federation, so
credentials stored in GitHub secrets are required. Publishing to Quay uses the
organization-level secrets `QUAY_USERNAME` and `QUAY_TOKEN`. Set them to a Quay
robot account and its token with write permission to the `daq-tools/kotori`
repository. When the secrets are not configured, the workflow skips the
respective registry and publishes to GHCR only.

The workflow publishes images for version tags, pull requests, branch builds
from manual workflow runs, and nightly builds. Release tags publish the version,
`<major>.<minor>`, and `latest` tags. Manual branch runs publish `branch-<name>`
tags; invalid tag characters are replaced with `-`, so a run on `feature/api`
publishes `branch-feature-api`. Scheduled runs publish `nightly` only. Neither
branch nor nightly runs update `latest`, which tracks tagged releases. Publishing
is skipped for Dependabot runs and pull requests from forks. To build and run the
image self-test locally, invoke:

```
compose_file="release/oci/test.yml"
docker compose --file "${compose_file}" build
docker compose --file "${compose_file}" run --rm sut
docker compose --file "${compose_file}" down --volumes --remove-orphans
```

The runtime image uses the Red Hat UBI10 Python 3.14 minimal base image and runs
as unprivileged UID 1001. The build stage uses Python 3.15 to build the package
wheel. Build tooling, `pip`, and `uv` are removed after installation, and
`mosquitto-clients` is not installed.
`release/oci/requirements-overrides.txt` keeps transitive Python dependencies on
patched versions.

Local OCI image builds require a regular Git clone. In a Git worktree, `.git`
is a pointer to a path outside the Docker build context, so `versioningit`
cannot determine the package version during the image build.

## Troubleshooting

If you are observing messages like this when building for `arm64v8`:

```
Processing triggers for libc-bin (2.31-13+deb11u2) ...
qemu: uncaught target signal 11 (Segmentation fault) - core dumped
Segmentation fault
```

you might be happy to hear that we found a solution at [Kotori issue #73]
already: You will probably need a more recent version of
`qemu-aarch64-static`. Version 4.2.1 did not work, but version 5.0.0 did.

[docker]: https://docker.com/
[install docker]: https://docs.docker.com/get-docker/
[kotori issue #73]: https://github.com/daq-tools/kotori/issues/73
