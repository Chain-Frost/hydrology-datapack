# Hydrology Datapack

Australian PMP and GSAM reference data, ARR climate tables, a QGIS viewer and BoM 2016 Western Australia design rainfall.

## Download

[**Download the latest Hydrology Datapack**](https://github.com/Chain-Frost/hydrology-datapack/releases/latest)

Choose the direct ZIP at the top of the release notes. Check its SHA-256,
extract it once into an empty folder and open `pmp-gis.qgs` there. Keep
the folder structure intact. The manifest and notices are in `profiles/complete/`.

**PMP Toolkit users** can use the separate sealed ZIP, detached index and
project configuration linked on the same release. Follow that version's
installation commands.

### Pinned downloads

[v1.3.0 direct ZIP](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.3.0/hydrology-datapack-1.3.0-direct.zip) (398,370,540 bytes) · [SHA-256 checksums](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.3.0/checksums.json)

Extract the ZIP once into an empty folder. Open `pmp-gis.qgs` there and keep the folder structure intact. The WA design rainfall NetCDF is at `profiles/complete/resources/bom-ifd-wa-2016/bom_ifd_2016_wa-coverage.nc`.

**PMP Toolkit users** can instead [download the sealed installer, index and project configuration](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0). Follow the [installation and verification instructions](docs/DIRECT_DOWNLOAD.md#download-options). The [original v1.2.0 download](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0) remains available for existing scripts.

## About the data

Check method applicability and source notices for your catchment. The datasets retain their original units and applicability limits. [Dataset notices](THIRD_PARTY_NOTICES.md) document attribution, and the [tooling licence](LICENSE) covers the repository code.

## Preparing a release

- [One-merge publication from approved inputs](docs/DISTRIBUTION.md#one-merge-publication)

- [Approval, publication and recovery](docs/DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)

- [Transport contract](docs/CONTRACT.md)
- [Release procedure](docs/DISTRIBUTION.md#review-and-release-sequence) and [release-note template](docs/RELEASE_NOTE_TEMPLATE.md)
- [Source records](docs/PROVENANCE.md) and [development checks](CONTRIBUTING.md)
