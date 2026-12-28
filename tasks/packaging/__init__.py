from invoke import Collection

from . import environment, ospackage

namespace = Collection(environment, ospackage)
