```{include} ../_resources.md
```

(setup-python-package)=

# Install Python package from PyPI

## Introduction

Kotori can be installed in different variants.

Setting up Kotori as Python package is suitable for installing on platforms
where there is no native distribution package available yet.

We recommend installing Kotori with [uv] into a [virtualenv] instead of
modifying your distribution Python. In this manner, your installation will not
require root permissions and the Python libraries of your system distribution
will stay completely untouched.

When aiming to work on the source code of Kotori, we recommend to read the
documentation about how to {ref}`kotori-sandbox`.

(setup-python-package-cpython)=

## Installation on CPython

### Prerequisites

Installing Kotori as a Python package might need development tools properly
installed, and [uv] available on your system:

```
apt install build-essential python3-dev libffi-dev libssl-dev
```

### From PyPI

Kotori releases are published to <https://pypi.org/project/kotori/>

```
# Create and activate a virtualenv
uv venv .venv
source .venv/bin/activate

# Install latest Kotori release with extra features "daq" and "export"
uv pip install kotori[daq,export]

# Install more extra features
uv pip install kotori[daq,daq-fineoffset,daq-geospatial,export,plotting,scientific,firmware]

# Install particular version
uv pip install kotori[daq,export]==0.26.6
```

### From git repository

```
uv pip install --editable git+https://github.com/daq-tools/kotori.git#egg=kotori[daq]
```

:::{seealso}
<https://docs.astral.sh/uv/pip/packages/>
:::

(setup-python-virtualenv)=

### Using virtualenv

```
# Create virtualenv
uv venv .venv

# Activate virtualenv
source .venv/bin/activate

# Install package
uv pip install kotori
```

(run-on-pypy)=

(setup-python-package-pypy)=

## Installation on PyPy

### Prerequisites

```
brew install pypy3 openblas lapack
```

### Using virtualenv

```
uv venv --python pypy3 .venvpypy
source .venvpypy/bin/activate

export OPENBLAS="$(brew --prefix openblas)"
export LAPACK="$(brew --prefix lapack)"
uv pip install --no-binary=numpy kotori[daq,export]
```
