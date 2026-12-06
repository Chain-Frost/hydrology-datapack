# Hydrology Datapack

Canonical distribution project for versioned prepared Australian hydrological reference data, including BoM PMP, ARR rainfall, temporal patterns, climate and loss resources, and qualified GIS data. Each published profile has independently reviewed admission and provenance.

**Historical public releases (v1).** The immutable [v0.1.0-public.3 baseline](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.3) contains 20 prepared PMP resources in seven profiles and a separate QGIS companion. The immutable [v0.1.0-public.4 supplement](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.4) supplies GSAM and its paired vectors profile. Use [PMP Toolkit v0.1.0.dev3](https://github.com/Chain-Frost/pmp-toolkit/releases/tag/v0.1.0.dev3) and the [pinned installation guide](https://github.com/Chain-Frost/pmp-toolkit/blob/main/docs/DATAPACK.md) to install the published packs offline.

Current packaging uses the [v2 transport contract](docs/CONTRACT.md). The [cutover](https://github.com/Chain-Frost/hydrology-datapack/issues/20) records the separate, newly versioned PMP baseline and GSAM supplement.

Bounded GSDM/GTSMR scientific acceptance and public distribution do not establish site-specific applicability or adoption. Consult the delivered source notices, source links and transformation records. Preserve existing immutable releases; new source material requires item-specific admission and review. Routine repository CI is Windows Python 3.11 only, with 3.11–3.14 compatibility retained subject to dependencies. Source documents, raw archives and preparation dependencies stay in authorised development storage.

- [Manifest and compatibility contract](docs/CONTRACT.md)
- [Architecture, governance and release procedure](docs/DISTRIBUTION.md)
- [Source attribution and licence records](docs/PROVENANCE.md)
- [Combined distribution candidate and retained profile identities](docs/DISTRIBUTION_CANDIDATE.md)
- [Reproducible multi-profile and current Toolkit acceptance](docs/DISTRIBUTION_ACCEPTANCE.md)
- [Development and synthetic verification](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

The [Sustainable Use License 1.0](LICENSE) covers original tooling. Each dataset ships with its applicable source notices, permissions and disclaimer. See [the data notice index](THIRD_PARTY_NOTICES.md).
