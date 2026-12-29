# Direct data download 1.3.0

[Release v1.3.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0) changes the download layout. The sealed v2 pack,
manifest, resource files, source notices and verification records retain their
1.2.0 identities. Keep [v1.2.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0)
available for existing pinned installations. The direct archive is a convenience
download outside the Toolkit transport contract.

For new setups use the [v1.4.0 complete ZIP](../README.md#download-and-use-v140).

## Historical download options

**Direct data** — Extract `hydrology-datapack-1.3.0-direct.zip` (398,370,540 bytes)
once into an empty directory. Open `pmp-gis.qgs` there. Under `profiles/complete/`,
see `manifest.json` for file hashes, `THIRD_PARTY_NOTICES.md` for terms and
`resources/bom-ifd-wa-2016/bom_ifd_2016_wa-coverage.nc` for WA design rainfall.
Consult the individual resource limits before use.

**PMP Toolkit** — Keep `hydrology-datapack-1.2.0-complete.zip` (398,240,015 bytes),
`hydrology-datapack-1.2.0-complete.index.json` and `project.json` together.
With a NetCDF-capable Toolkit such as dev4, run from that directory:

```sh
pmp-toolkit data install hydrology-datapack-1.2.0-complete.zip --config project.json
pmp-toolkit data verify --config project.json
```

Check downloaded assets against the independently verified `checksums.json`.

For automatic historical annual GSAM complete storms, also install the published
[v1.3.1 pre-burst supplement](GSAM_PREBURST_ACCEPTANCE.md) in a separate Toolkit
data root. Both profiles are available together in the
[published v1.4.0 archive](CONSOLIDATED_RELEASE.md#published-complete-zip-v140).

## Prepare offline

Use the [development environment](../CONTRIBUTING.md) with the published
`hydrology-datapack-v1.2.zip` outside Git. Allow about 1.2 GB of additional
temporary disk space. Choose a fresh output directory.

```sh
python -m tools.preparation.direct_download ../hydrology-datapack-v1.2.zip ../candidate
```

The command checks the published outer size and SHA-256 before opening members.
It validates the sealed installation and writes five files. The direct ZIP keeps
the existing map paths and corrects the six layer-tree references to match them.
The two download options contain the same datasets. Users need only one option.

## Review before release

- Reproduce the output and compare the four asset hashes and lengths. The direct
  ZIP candidate SHA-256 is `c32de17cdb4bdb3f48ad0a9bcb691c40cc755805cb1d5b4b37b2cc50b658ef8f`.
- Extract the direct ZIP once. Verify the manifest hash against the sealed index,
  all 64 file hashes, 27 resources, six map and six tree references, and both
  GeoPackage layer names. Confirm no ZIP remains inside the direct download.
- Verify both Toolkit commands against the separate assets and confirm 27 resources.
- Follow the [review and release sequence](DISTRIBUTION.md#review-and-release-sequence)
  and obtain owner approval before publication. Keep the draft and public asset
  checks separate from local preparation.

## Published release and read-only checks

Release 489735918 is immutable at `15cbaeedab8d2e91c12ba64482c8938f505b50cb`
with the [reviewed inventory](../.github/releases/v1.3.0.json).
The builder ran at `385d9054eb301a59b4a8ea45864263950e67c604`.
Do not stage a second copy. The one-time staging workflow has been
replaced by a read-only check. Run it on the published inventory with

```sh
python -m tools.verification.release audit v1.3.0
```

This check uses authenticated GitHub reads. Before publication it checks
the source and staging records, including the actual download step. After
publication it verifies all five public files and their attestations.
Follow the [approval and recovery process](DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr).
Keep the original v1.2 download and Toolkit pins available.
