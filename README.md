# Hydrology Datapack

Australian PMP and GSAM reference data, ARR climate tables, a QGIS viewer and BoM 2016 Western Australia design rainfall.

## Download and use v1.4.0

Download [hydrology-datapack-1.4.0-complete.zip](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.4.0/hydrology-datapack-1.4.0-complete.zip)
into a staging directory. The ZIP contains the 27 baseline
resources, nine historical GSAM pre-burst series and the QGIS viewer. Compare
the ZIP's SHA-256 with the [publication receipt](https://github.com/Chain-Frost/hydrology-datapack/issues/44#issuecomment-8155363618)
before extracting the verified ZIP into an empty directory.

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

## Upgrade or reproduce an assessment

Extract each release into a separate directory. Keep the previous directory
and its matching Toolkit wheel for replay. The v1.4.0 ZIP combines the
`complete` 1.2.0 baseline and `bom-gsam-preburst` 1.3.1 profile. These version
differences are expected. No supplementary download or second installation
step is required.

With the Toolkit and its dependencies installed, disconnect from the network
and run both verification commands above in the new directory. If either
fails, check the archive digest and extract a fresh copy with the directory
structure intact. Keep the original project configuration and indices for
comparison. Record the ZIP digest, Toolkit version and selected profile
identities with the assessment.

For [polygon assessment examples](https://github.com/Chain-Frost/pmp-toolkit/blob/main/docs/PRACTICAL_WORKFLOW.md)
use the extracted `project.json`. The [storm guide](https://github.com/Chain-Frost/pmp-toolkit/blob/main/docs/MODEL_EXPORTS.md#automatic-gsam-pre-burst)
explains when to select antecedent rainfall and check longer durations.

## About the data

Check method applicability and source notices for your catchment. The datasets retain their original units and applicability limits. [Dataset notices](THIRD_PARTY_NOTICES.md) document attribution, and the [tooling licence](LICENSE) covers the repository code.

## Preparing a release

- [One-merge publication from approved inputs](docs/DISTRIBUTION.md#one-merge-publication)

- [Approval, publication and recovery](docs/DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)

- [Transport contract](docs/CONTRACT.md)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source records](docs/PROVENANCE.md) and [development checks](CONTRIBUTING.md)
