# Consolidated Hydrology Datapack release

[Datapack v1.2](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0)
is the current release. Its one ZIP contains 27 resources for the Australian
PMP baseline, GSAM, ARR climate references and BoM 2016 Western Australia
design rainfall (IFD), plus the QGIS viewer. The annual EPW grid and shared
GIS resources are each delivered once.

[The SHA-256 inventory](https://github.com/Chain-Frost/hydrology-datapack/releases/download/v1.2.0/datapack-v1.2.json)
lists final dataset paths, file identities and formats. For direct ingestion,
use the release downloader to unpack the data. For Toolkit installation, use
`--sealed` and the enclosed `toolkit/project.json`. The installer profile is
`complete`, pack version `1.2.0`. PMP and GSAM can use the same registry.

## Verified release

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
