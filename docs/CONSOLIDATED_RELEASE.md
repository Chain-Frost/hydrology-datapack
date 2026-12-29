# Consolidated Hydrology Datapack release

## Published complete ZIP v1.4.0

The [v1.4.0 archive](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.4.0/hydrology-datapack-1.4.0-complete.zip) packages the 27-resource
`complete` 1.2.0 baseline and the nine-resource `bom-gsam-preburst` 1.3.1
profile in one ZIP. It retains the two manifests, trusted index pins and
source records, plus one QGIS viewer. Follow the [download and verification
instructions](../README.md#download-and-use-v140).

The released archive is 398,478,242 bytes with SHA-256
`50e548e05dac3fa0b1c72978044bd1331f30fdd2c020758aba6034768999d86f`.
See the [publication evidence](https://github.com/Chain-Frost/hydrology-datapack/issues/44#issuecomment-8155363618) and the
[released pair replay with Toolkit v0.1.7](https://github.com/Chain-Frost/pmp-toolkit/issues/1#issuecomment-8155445581).

## Historical downloads

[Datapack v1.2.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0)
introduced the `complete` profile. Its ZIP contains 27 resources for the Australian
PMP baseline, GSAM, ARR climate references and BoM 2016 Western Australia
design rainfall (IFD), plus the QGIS viewer. The annual EPW grid and shared
GIS resources are each delivered once.

[The SHA-256 inventory](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.2.0/datapack-v1.2.json)
lists final dataset paths, file identities and formats. For direct ingestion,
use the release downloader to unpack the data. For Toolkit installation, use
`--sealed` and the enclosed `toolkit/project.json`. The installer profile is
`complete`, pack version `1.2.0`. PMP and GSAM can use the same registry.

[Datapack v1.3.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0)
provides the same baseline in the [direct download and sealed installer](DIRECT_DOWNLOAD.md).
For historical annual complete storms, pair it with the [published v1.3.1 supplement](GSAM_PREBURST_ACCEPTANCE.md),
which supplies five Coastal and four Inland pre-burst series in a separate
Toolkit data root.

## Verified v1.2.0 release

- The release ID is `473119258`. GitHub signed the immutable tag and all three
  assets. The bundle SHA-256 is
  `b2ae9d088bf168d9cc2cbffc943a47d605740def551bd762689dd1f2619ae4ea`.
- The [paired Toolkit build](https://github.com/Chain-Frost/pmp-toolkit/actions/runs/47873842515)
  installed and verified all 27 resources. The exact published dev4 software
  acceptance remains with [Toolkit #83](https://github.com/Chain-Frost/pmp-toolkit/pull/83).
- The WA NetCDF contains 522 probability–duration bands on the EPSG:4283
  native grid at 0.025 degrees. Its SHA-256 is
  `aaf1c6eed0eef19fb1117948a8900b0331e8712ba8678e22543fa1dc98fe9f6a`.
  The owner approved the prepared NetCDF for admission under
  [Datapack #21](https://github.com/Chain-Frost/hydrology-datapack/issues/21).
  Consumers decode the resource and assess project applicability separately.

The [distribution procedure](DISTRIBUTION.md#review-and-release-sequence)
governs future releases. Keep source notices, transformation records and
scientific resource IDs and schemas bound to the exact delivered payloads.
