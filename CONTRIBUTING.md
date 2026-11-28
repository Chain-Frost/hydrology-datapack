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

Set `DATAPACK_TEST_TOOLKIT_WHEEL` to a wheel built from the merged Toolkit foundation `69750af8ea63222e2ebef45cff99c136ea3c4672` to include the clean-wheel lookup test. CI builds that exact wheel and runs the full suite on Windows and Linux with 3.11 and 3.14. The wheel test installs from the local file without an index or dependencies. Its isolated probe uses the installed Toolkit package for compatibility and standard-library reads of the prepared resource, notice and verification metadata with socket use disabled. Product provider verification will follow in Toolkit #6.

Converters belong in `tools/preparation/`. Their permitted synthetic fixtures and independent verification belong in `tests/` and `tools/verification/`. Keep original bytes, restricted outputs and unpublished evidence outside the checkout. Review the source disposition before adding any real prepared asset.
