# Contributing

Coordinate changes through [Toolkit #28](https://github.com/Chain-Frost/pmp-toolkit/issues/28) and the relevant resource issue. Keep preparation and independent verification separate. Use Python 3.11-compatible typing and focused PRs. Run Ruff, strict Pyright and synthetic tests before pushing. Use an independent reviewer for the exact head, with scientific verification and rights admission tracked per resource.

Use a Python 3.11–3.14 development environment. Install the dev group and run the synthetic demonstration from the repository root.

```sh
python -m pip install --upgrade "pip>=25.1"
python -m pip install --group dev
python -m ruff check tools tests
python -m ruff format --check tools tests
python -m pyright
python -m tools.verification.demo_pack build/synthetic
python -m pytest
```

Set `DATAPACK_TEST_TOOLKIT_WHEEL` to a wheel from the current compatible Toolkit build and `DATAPACK_TEST_TOOLKIT_WHEELHOUSE` to a local directory containing its runtime dependency wheels to include the clean-wheel test. Prepare the dependency wheelhouse before the offline test, for example with `python -m pip download --only-binary=:all: --dest WHEELHOUSE TOOLKIT_WHEEL`. The test installs into a fresh environment with `--no-index`, then exercises the installed Toolkit installer, trusted indices, registry inventory, JSON lookup and profile selection with socket use disabled. The current-wheel distribution acceptance test deliberately exercises historical version metadata; the fixture schema and resource hashes are verified, and the actual installed wheel version is recorded.

CI builds the Toolkit commit selected by `TOOLKIT_TEST_COMMIT` in [the contract workflow](.github/workflows/contract.yml) and records the resulting wheel SHA-256 in the job log. This is a reproducible test input and acceptance record, not a permanent requirement to use that historic commit or wheel. Routine PR and main CI uses only Windows Python 3.11, including the existing synthetic distribution and installed Toolkit checks. The supported Python range remains 3.11–3.14; targeted additional compatibility tests may be warranted by material changes. Advance the test build when qualifying a newer Toolkit; runtime compatibility uses the supported envelope and resource schemas, not the legacy manifest's tested-version list. For portable data-only releases, follow the [platform selection criteria](docs/DISTRIBUTION_ACCEPTANCE.md#platform-selection). A real distribution must retain its own tested commit, wheel digest, environment and actual resource inventory in release evidence. See [distribution acceptance](docs/DISTRIBUTION_ACCEPTANCE.md).

Converters belong in `tools/preparation/`. Their permitted synthetic fixtures and independent verification belong in `tests/` and `tools/verification/`. Keep original bytes, restricted outputs and unpublished evidence outside the checkout. Review the source disposition before adding any real prepared asset.
