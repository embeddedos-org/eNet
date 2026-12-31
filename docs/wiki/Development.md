# Development

## Contribution source of truth

No root `CONTRIBUTING` file was found on `master` during this publication.

Before proposing a change, also review the [README](https://github.com/embeddedos-org/eNet/blob/master/README.md). Keep changes scoped, add tests appropriate to the affected behavior, and follow the repository's current automation and review requirements.

## Build and dependency inputs found

None found in the inspected default-branch tree.

## Tests found in the default-branch tree

- `ci/test_check_docs.py`: unit tests for the docs check, `ci/check_docs.py`

## Documented test commands

From the root README. Both commands need only the Python standard library:

```sh
python3 ci/check_docs.py
python3 -m unittest discover -s ci -p 'test_*.py'
```

## Verification baseline

This inventory comes from `master` at [`c005e99209a3`](https://github.com/embeddedos-org/eNet/commit/c005e99209a39eb6ab7eede30e57933d208d4984). Re-check the source tree when that commit is no longer current.
