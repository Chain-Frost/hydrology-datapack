# Hydrology Datapack

Versioned Australian hydrology reference data for engineering workflows. Download the release for the dataset you need and use the software version listed on that release page.

## Published datasets

| Release | What you can download | Tested installation |
| --- | --- | --- |
| [Australian Rainfall and Runoff climate rainfall adjustment rates · public.1](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.1) | Rainfall adjustment rates from ARR Book 1 v4.2. Supply your own warming assumption. | PMP Toolkit 0.1.0.dev1 |
| [GSDM tables and ARR climate rainfall rates · public.2](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.2) | Selected Generalised Short-Duration Method (GSDM) tables, temporal distributions, seasonal moisture factors and ARR adjustment rates. | PMP Toolkit 0.1.0.dev1 |
| [PMP baseline, ARR climate references and QGIS viewer · public.3](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.3) | Full baseline with GSDM and Generalised Tropical Storm Method (GTSMR) tables and grids, PMP GIS references, ARR rainfall adjustment rates and global warming projections. The QGIS viewer uses the matching 'spatial' and 'vectors' profiles. | [PMP Toolkit 0.1.0.dev3 baseline guide](https://github.com/Chain-Frost/pmp-toolkit/blob/v0.1.0.dev3/docs/DATAPACK.md#install-public3) |
| [GSAM and PMP GIS reference data · public.4](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v0.1.0-public.4) | Generalised Southeast Australia Method (GSAM) extreme precipitable water and terrain grids, depth–area tables and temporal distributions, with companion PMP GIS references. | [PMP Toolkit 0.1.0.dev3 GSAM guide](https://github.com/Chain-Frost/pmp-toolkit/blob/v0.1.0.dev3/docs/DATAPACK.md#gsam-supplement) |

Download the profile ZIP and its matching verification index. Keep their filenames and use the release page's pinned index hash or installation guide. Installation from downloaded files works offline. Keep the baseline and GSAM supplement in separate data roots and project registries. These public releases use the v1 transport and their listed Toolkit versions. The current v2 development installer needs v2 packs. Follow the [v2 cutover](https://github.com/Chain-Frost/hydrology-datapack/issues/20) for the separate baseline and GSAM release versions.

## Datasets in preparation

| Dataset | Status |
| --- | --- |
| [BoM 2016 Western Australia design rainfall (IFD)](https://github.com/Chain-Frost/hydrology-datapack/issues/21) | A prepared WA reference exists for local use. Public profile admission and distribution are tracked separately. |
| [ARR point and areal temporal patterns](docs/ARR_TEMPORAL_PATTERN_ADMISSION.md) | Prepared candidate awaiting public admission. The PMP temporal distributions in the table above serve PMP methods. |
| [ARR regional climate loss rates](docs/evidence/arr-loss-rates-public-staging.json) | Public-release candidate staged. Publication is pending. |

Check each release's applicability limits and source notices before using the data for a catchment assessment. Source links, attribution, terms and transformation records accompany the profiles. The [tooling licence](LICENSE) and [dataset notices](THIRD_PARTY_NOTICES.md) cover their respective materials.

## Preparing a release

- [Transport contract and profile naming](docs/CONTRACT.md#identity-and-storage)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source attribution and licence records](docs/PROVENANCE.md)
- [Historical profile inventory](docs/DISTRIBUTION_CANDIDATE.md) and [distribution acceptance](docs/DISTRIBUTION_ACCEPTANCE.md)
- [Development and synthetic verification](CONTRIBUTING.md) and [changelog](CHANGELOG.md)
