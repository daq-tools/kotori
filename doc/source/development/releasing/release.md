```{include} ../../_resources.md
```

(kotori-release)=

# Make a new release

## Update changelog

Reflect the upcoming release within the `CHANGELOG.md` file in the
root directory of the repository. Then, commit the changes to this file.

## Cut release

Add a tag reflecting the version number, for example `v27.1.1`, and
finally push the repository and its tags to its origin:

```
git tag v27.1.1
make release
```

:::{note}
The project uses [Calendar Versioning] (CalVer) with the `YY.M.W` format, and
version tags are prefixed with `v`.
:::

## Build and publish packages

After cutting a release, we're ready to proceed to {ref}`kotori-build`.
