# Consolidated Hydrology Datapack release

[Datapack #20](https://github.com/Chain-Frost/hydrology-datapack/issues/20) and [Datapack #21](https://github.com/Chain-Frost/hydrology-datapack/issues/21) coordinate one public release page for the PMP baseline, GSAM and BoM 2016 Western Australia design rainfall (IFD).

## Release layout

Use the planned `v0.1.0-cutover.1` release tag so Toolkit's existing baseline release acceptance can use the seven reviewed baseline index pins. Attach the two already staged GSAM profiles to the same release page with their exact `0.1.0-cutover.gsam.1` filenames and indexes. Retain the existing separate project configurations and data roots for the two pack versions. The download links on the release page must use the actual GitHub release tag even when a filename contains a different pack version.

| Dataset selection | Profiles | Installation |
| --- | --- | --- |
| Australian PMP baseline and ARR climate references | Seven ZIP/index pairs pinned in the [Toolkit baseline configuration](https://github.com/Chain-Frost/pmp-toolkit/blob/c24a9e60386c61bd6e367baeeca088d67b8b0957/examples/hydrology-baseline-project.json) | Verify the selected baseline root and registry. |
| GSAM and its GIS references | Two ZIP/index pairs pinned in the [Toolkit GSAM configuration](https://github.com/Chain-Frost/pmp-toolkit/blob/c24a9e60386c61bd6e367baeeca088d67b8b0957/examples/hydrology-gsam-project.json) | Install both profiles in the GSAM root and registry. |
| BoM 2016 WA design rainfall | New `bom-ifd-wa-2016` profile based on the prepared spatial NetCDF | Use its matching index and a consumer with spatial NetCDF transport support. A design-rainfall reader is a separate consumer function. |

The four historical public releases are immutable replay records. The consolidated release can use the existing baseline and GSAM assets without changing their manifests, notices or scientific bytes. ARR temporal patterns and regional climate loss rates keep their own admission evidence. List them on the release page only when their exact delivered profiles are approved for that release.

## WA source and release checks

The owner-local intake reuses the prepared NetCDF and its source inventory, VRT, notice and validation records. The NetCDF has 522 event bands on an EPSG:4283 grid at 0.025 degrees. The retained source inventory lists 60 extent tiles. The intake matches the existing NetCDF SHA-256 `aaf1c6eed0eef19fb1117948a8900b0331e8712ba8678e22543fa1dc98fe9f6a`. These are prepared-data custody and transport facts. Check the admitted coverage and limitations against the existing evidence before writing the public notes.

1. Review the exact BoM source terms and WA redistribution basis independently. Record the approved notice, payload schema and verification evidence for the actual NetCDF in #21. Retain the originals in authorised custody. Stage the final profile with the canonical builder and read it back through the paired installed consumer, with index, hash and CRS checks.
2. Prepare one reviewed release inventory covering the nine pinned PMP and GSAM profile pairs and the approved WA profile. Use the release-note template from [Datapack #22](https://github.com/Chain-Frost/hydrology-datapack/pull/22) with a single download table. Add an optional QGIS companion only when its exact package and relative sources have been reviewed against the delivered profiles.
3. Review and verify the exact draft and request the owner publication decision following the [release procedure](DISTRIBUTION.md#review-and-release-sequence). After publication, verify the immutable tag, asset digests and attestation, then confirm the Toolkit release pairing against the actual public downloads. Keep Toolkit dev4 release selection pending until the consolidated data release and exact consumer pairing are ready.
