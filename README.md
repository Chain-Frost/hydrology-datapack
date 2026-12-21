# Hydrology Datapack

Australian PMP and GSAM reference data, ARR climate tables, a QGIS viewer and BoM 2016 Western Australia design rainfall.

## Download

[**Download Datapack v1.2**](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.2.0/hydrology-datapack-v1.2.zip)

Save [download-datapack.py](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.2.0/download-datapack.py) and run:

```sh
python download-datapack.py
```

The downloader verifies the ZIP, unpacks the data and prints the path to the WA NetCDF. The [dataset inventory](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.2.0/datapack-v1.2.json) lists paths and SHA-256 hashes for scripts.

Open `datapack/pmp-gis.qgs` to inspect the PMP grids in QGIS. For PMP Toolkit installation, use a build with v2 NetCDF transport support, run the downloader with `--sealed`, and follow the included README.

## About the data

Check method applicability and source notices for your catchment. The datasets retain their original units and applicability limits. [Dataset notices](THIRD_PARTY_NOTICES.md) document attribution, and the [tooling licence](LICENSE) covers the repository code.

The [v1.3.0 candidate](docs/DIRECT_DOWNLOAD.md) separates the one-extraction
GIS download from the sealed Toolkit installer. Continue using v1.2 until
public verification is complete.

## Preparing a release

- [Approval, publication and recovery](docs/DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)

- [Transport contract](docs/CONTRACT.md)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source records](docs/PROVENANCE.md) and [development checks](CONTRIBUTING.md)
