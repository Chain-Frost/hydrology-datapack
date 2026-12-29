# Hydrology Datapack

Australian PMP and GSAM reference data, ARR climate tables, a QGIS viewer and BoM 2016 Western Australia design rainfall.

## Download and use v1.4.0

Download [hydrology-datapack-1.4.0-complete.zip](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.4.0/hydrology-datapack-1.4.0-complete.zip)
and extract it once into an empty directory. The ZIP contains the 27 baseline
resources, nine historical GSAM pre-burst series and the QGIS viewer. Compare
the ZIP's SHA-256 with the [publication receipt](https://github.com/Chain-Frost/hydrology-datapack/issues/44#issuecomment-8155363618).

Open `pmp-gis.qgs` in QGIS. For [PMP Toolkit](https://github.com/Chain-Frost/pmp-toolkit/blob/main/docs/RELEASE.md#current-standard-release),
verify the two configurations from the extraction directory:

```sh
pmp-toolkit data verify --config project.json
pmp-toolkit data verify --config preburst.json
```

Use `project.json` for the baseline. For historical annual GSAM complete storms,
use the pre-burst arguments in the included `README.txt`. Keep the provided
configuration files, indices and registry together. Both profiles are ready
to use offline after extraction.

For Western Australian design rainfall, see the
[Ryan Hydrology reader](https://github.com/Chain-Frost/ryan-hydrology#windows-gis-and-hdf5).
For an earlier assessment, see the [historical downloads and replay pins](docs/CONSOLIDATED_RELEASE.md#historical-downloads).

## About the data

Check method applicability and source notices for your catchment. The datasets retain their original units and applicability limits. [Dataset notices](THIRD_PARTY_NOTICES.md) document attribution, and the [tooling licence](LICENSE) covers the repository code.

## Preparing a release

- [One-merge publication from approved inputs](docs/DISTRIBUTION.md#one-merge-publication)

- [Approval, publication and recovery](docs/DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)

- [Transport contract](docs/CONTRACT.md)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source records](docs/PROVENANCE.md) and [development checks](CONTRIBUTING.md)
