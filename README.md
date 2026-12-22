# Hydrology Datapack

Australian PMP and GSAM reference data, ARR climate tables, a QGIS viewer and BoM 2016 Western Australia design rainfall.

## Download

[**Download Hydrology Datapack v1.3.0**](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.3.0/hydrology-datapack-1.3.0-direct.zip) (398,370,540 bytes) · [SHA-256 checksums](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.3.0/checksums.json)

Extract the ZIP once into an empty folder. Open `pmp-gis.qgs` there and keep the folder structure intact. The WA design rainfall NetCDF is at `profiles/complete/resources/bom-ifd-wa-2016/bom_ifd_2016_wa-coverage.nc`.

**PMP Toolkit users** can instead [download the sealed installer, index and project configuration](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0). Follow the [installation and verification instructions](docs/DIRECT_DOWNLOAD.md#download-options). The [original v1.2.0 download](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0) remains available for existing scripts.

### Optional GSAM pre-burst supplement

For historical annual complete storms, install the [v1.3.1 ZIP and index](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1) in a separate data root alongside the v1.3.0 baseline. The supplement adds nine pre-burst series and leaves the design burst and GIS files unchanged. See [installation checks and limits](docs/GSAM_PREBURST_ACCEPTANCE.md).

## About the data

Check method applicability and source notices for your catchment. The datasets retain their original units and applicability limits. [Dataset notices](THIRD_PARTY_NOTICES.md) document attribution, and the [tooling licence](LICENSE) covers the repository code.

## Preparing a release

- [Approval, publication and recovery](docs/DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)

- [Transport contract](docs/CONTRACT.md)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source records](docs/PROVENANCE.md) and [development checks](CONTRIBUTING.md)
