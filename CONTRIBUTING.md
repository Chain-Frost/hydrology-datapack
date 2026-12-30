# Contributing

Coordinate changes through [Toolkit #28](https://github.com/Chain-Frost/pmp-toolkit/issues/28) and the relevant resource issue. Keep preparation and independent verification separate. Use Python 3.11-compatible typing and focused PRs. Run Ruff, strict Pyright and synthetic tests before pushing. Use an independent reviewer for the exact head, with scientific verification and rights admission tracked per resource.

Use a Python 3.11–3.14 development environment. Install the dev group and run the synthetic demonstration from the repository root.

```sh
python -m pip install --upgrade "pip>=25.1"
python -m pip install --group dev
python -m ruff check tools tests gis
python -m ruff format --check tools tests gis
python -m pyright
python -m tools.verification.demo_pack build/synthetic
python -m pytest
```

Set `DATAPACK_TEST_TOOLKIT_WHEEL` to a wheel from the current compatible Toolkit build and `DATAPACK_TEST_TOOLKIT_WHEELHOUSE` to a local directory containing its runtime dependency wheels to include the clean-wheel test. Prepare the dependency wheelhouse before the offline test, for example with `python -m pip download --only-binary=:all: --dest WHEELHOUSE TOOLKIT_WHEEL`. The test installs into a fresh environment with `--no-index`, then exercises the installed Toolkit installer, trusted indices, registry inventory, JSON lookup and profile selection with socket use disabled. The current-wheel distribution acceptance test deliberately exercises historical version metadata; the fixture schema and resource hashes are verified, and the actual installed wheel version is recorded.

[Contract CI](.github/workflows/contract.yml) checks out the latest PMP Toolkit `main` once per run. It records the resolved commit before building and logs the wheel SHA-256. Use that exact commit for a replay. A rerun can select a newer commit. Routine PR and main CI uses only Windows Python 3.11, including the existing synthetic distribution and installed Toolkit checks. The supported Python range remains 3.11–3.14; targeted additional compatibility tests may be warranted by material changes. Runtime compatibility uses the supported envelope and resource schemas, not the legacy manifest's tested-version list. For portable data-only releases, follow the [platform selection criteria](docs/DISTRIBUTION_ACCEPTANCE.md#platform-selection). A real distribution must retain its own tested commit, wheel digest, environment and actual resource inventory in release evidence. See [distribution acceptance](docs/DISTRIBUTION_ACCEPTANCE.md).

Converters belong in `tools/preparation/`. Their permitted synthetic fixtures and independent verification belong in `tests/` and `tools/verification/`. Keep original bytes, restricted outputs and unpublished evidence outside the checkout. Review the source disposition before adding any real prepared asset.

Use NumPy-style docstrings for preparation and verification tools, transport
contracts and the QGIS builder. Start with a concise summary. For converters and
validation entry points, document inputs, returns, meaningful failures, units
and supported domains, and refer to the applicable source edition or preparation
guide. A one-line docstring is sufficient for a self-explanatory helper. Ruff
checks the NumPy convention for project code. Test modules are exempt.

## Docstring validation trial

The Windows Python 3.11 contract job checks the five preparation modules
listed below. The pilot covers public docstring presence, section names and order (GL06–08), parameter
completeness and formatting (PR01–10), Returns completeness and formatting
(RT01–05), a Yields section for generators detected by the static checker
(YD01), and descriptions for any See Also entries (SA02–04). RT01 applies to
functions with a value return. Document resource identity, source units and
missing values where relevant. Review these against the preparation guides and
independent evidence. Ruff checks the NumPy style across the repository.

Run the same scoped checks from the repository root with the dev group installed.

```sh
python -X utf8 -m numpydoc lint --config . tools/preparation/temporal_patterns.py tools/preparation/scenario_tables.py tools/preparation/check_profile.py tools/preparation/gsam_preburst_profile.py tools/preparation/gsdm_dda.py
python -m pytest tools/preparation/temporal_patterns.py tools/preparation/scenario_tables.py tools/preparation/gsdm_dda.py
```

The normal pytest run includes all three example modules through testpaths.
Keep runnable `Examples` deterministic. The pilot uses synthetic inputs to
check temporal closure, preservation of a dry interval, conversion of the
monthly CSV table and preservation of an unavailable DDA endpoint. The
doctests require no original data or network access.

## Test coverage

Run `python -m coverage run --branch --source=tools -m pytest` in the development environment,
then `python -m coverage report -m`. CI instruments the existing pytest run once.
The job summary shows missing statements and branches. Download `pytest-coverage`
for HTML, XML and the pytest JUnit report. CI reports statement and branch rates
separately because the final column in the module table combines both metrics.

The isolated wheel test must pass in CI. Its time includes staging, installation,
offline lookups and cleanup. It resolves each resource through its own profile
and through the combined selection in one fresh environment. The isolated
interpreter runs without coverage dependencies. The percentages for
`wheel_probe.py` measure the synthetic protocol tests in the parent process.
They do not measure the installed Toolkit. Keep both checks when changing the probe.

Review new untested branches against the most recent successful main run. Prioritise
numerical boundaries, refusal paths and independent expected values. Start with advisory
targets of 90% statements and 80% branches overall, 95% and 90% for scientific kernels.
Establish a stable Windows baseline before enforcing a floor. Preserve independent
engineering evidence and never change tolerances to improve a coverage score.
