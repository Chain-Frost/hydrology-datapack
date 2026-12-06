# Hydrology Datapack

Canonical distribution project for independently versioned, prepared Australian hydrological reference data, including BoM PMP and independently admitted ARR rainfall, temporal-pattern, climate and loss resources and GIS data. Consumers include [PMP Toolkit](https://github.com/Chain-Frost/pmp-toolkit), PyRORB and Ryan Tools. The repository was renamed in place; historical release identities remain unchanged.

**Public baseline:** [v0.1.0-public.3](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.3), an immutable prerelease containing all 20 accepted prepared resources in seven profiles plus a separate QGIS companion. Use the checked [PMP Toolkit v0.1.0.dev3](https://github.com/Chain-Frost/pmp-toolkit/releases/tag/v0.1.0.dev3) wheel and the [installation guide](https://github.com/Chain-Frost/pmp-toolkit/blob/main/docs/DATAPACK.md) to install exact pinned ZIP/index pairs. The [independent release receipt](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7296341904) supplies the trusted index SHA-256 values, manifest pins and published asset identities. Offline installation and rule loading passed on Windows Python 3.11.16 and 3.14.6; the relocated six-layer QGIS project was accepted. The complete prepared distribution was [closed](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7297504567) under #11. No source checkout, original BoM files or conversion tools are required for calculations.

The [v0.1.0-public.4 supplement](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.4) adds the separately verified GSAM and vector profiles, supported by the published dev3 wheel. Follow the exact versioned installation selections in the Toolkit guide. Public.1–4 retain their original `pmp-datapack-` asset names and v1 envelopes. Future candidates use paired [v2 transport](docs/CONTRACT.md#transport-generation-2--repository-naming-cutover-20) and `hydrology-datapack-` names; published dev3 does not support v2 or Parquet. ARR candidate preparation is not a public distribution.

Bounded GSDM/GTSMR scientific acceptance and public distribution do not establish site-specific applicability or adoption. Consult the delivered source notices, source links and transformation records. Preserve existing immutable releases; new source material requires item-specific admission and review. Routine repository CI is Windows Python 3.11 only, with 3.11–3.14 compatibility retained subject to dependencies. Source documents, raw archives and preparation dependencies stay in authorised development storage.

- [Manifest and compatibility contract](docs/CONTRACT.md)
- [Architecture, governance and release procedure](docs/DISTRIBUTION.md)
- [Source attribution and licence records](docs/PROVENANCE.md)
- [Combined distribution candidate and retained profile identities](docs/DISTRIBUTION_CANDIDATE.md)
- [Reproducible multi-profile and current Toolkit acceptance](docs/DISTRIBUTION_ACCEPTANCE.md)
- [Development and synthetic verification](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

The [Sustainable Use License 1.0](LICENSE) covers original tooling. Each dataset ships with its applicable source notices, permissions and disclaimer. See [the data notice index](THIRD_PARTY_NOTICES.md).
