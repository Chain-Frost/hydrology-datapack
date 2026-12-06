# Distribution and governance

Datapack is the canonical home of the prepared resources, conversion entry points and validation evidence. Toolkit owns the runtime registry and installer. Programme ownership follows Toolkit #28, #6 and #16. Scientific preparation and verification stay in #24 for numerical data, #25 for vectors and #27 for national rasters.

## Storage and design

Track small rights-cleared JSON and compact GeoPackages in Git alongside schemas and preparation code. Prefer exact values and typed axes. Prefer GeoPackage for GIS layers and losslessly compressed tiled GeoTIFF for national grids. Preserve values, NoData mask, cell centres, orientation and evidenced CRS. Validate full parity, representative window reads and memory separately under #27.

Store large GeoTIFFs and ready-to-use profile bundles as versioned GitHub Release assets. Keep generated bundles and large rasters outside Git history. Git LFS is initially disabled. GitHub currently blocks ordinary Git files over 100 MiB and allows up to 1,000 release assets under 2 GiB each. The v1 profile bundle limit is 1900 MiB. Split profiles by usable resource set if necessary. If one raster exceeds the cap, review a lossless delivery design with #6/#27 before changing its representation. [Git file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) · [GitHub Release limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

The same canonical bytes can be mirrored into a Toolkit wheel only by a reproducible build pinned to a cleared Datapack version and verified resource hashes. A normal wheel installation and calculations never run source conversion tooling.

## Synthetic size evidence

On Windows with Rasterio 1.5.2 and GDAL 3.12.2, two fictional 2048 × 2048 float64 rasters used 256 × 256 tiles and an identical explicit NoData mask. The smooth raster varied gradually by row and column. The noisy raster used seeded uniform random values. DEFLATE used floating-point predictor 3. Decoded values and masks matched exactly, and 128 seeded 64 × 64 window reads matched both inputs. One observed complete window batch took 0.030–0.031 seconds uncompressed and 0.123–0.161 seconds with DEFLATE, including file open and comparisons.

| Pattern | Uncompressed | DEFLATE |
| --- | ---: | ---: |
| Smooth | 33,555,340 bytes | 3,934,803 bytes |
| Noisy | 33,555,340 bytes | 29,485,920 bytes |

The smooth DEFLATE TIFF also passed local packaging, installation and re-verification as a 3,938,219-byte synthetic spatial profile with a 357-byte detached index. This shows how data regularity affects size. Keep TIFF compression inside the file and store TIFF members in the bundle. Review measured full-resolution output sizes, mask parity and realistic window performance under #27 before freezing the real profiles.

## Current distribution

[Public.3](https://github.com/Chain-Frost/pmp-datapack/releases/tag/v0.1.0-public.3) is the complete admitted 20-resource/seven-profile release.
Its [independent receipt](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7296341904) and [coordinator disposition](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7297504567)
record the accepted asset, manifest, source and offline installation identities.
The previous candidate inventories and local dist.3 remain historical evidence;
do not rebuild or republish unchanged assets. Current tag creation/immutability
rulesets 28281885/28281884 and main ruleset 28281882 are active.
Public.3 was verified with 0.1.0.dev1. Its existing manifest version list records
that test history. Current Toolkit checks the supported envelope and resource
schemas/formats rather than an exact software version list. Software-only
upgrades do not require a new data release or changes to immutable manifests.

## Review and release sequence

For new release candidates following the repository rename, use the paired
v2 manifest/index contract and `hydrology-datapack-` asset prefix described
in [the contract](CONTRACT.md#transport-generation-2--repository-naming-cutover-20).
Retain existing public.1–4 and sealed local donor assets with their original
v1 names, hashes and manifests. The builder selects the asset prefix from
the actual manifest generation, not its filename or repository name.

The [combined candidate inventory](DISTRIBUTION_CANDIDATE.md) records the
historical prepared-profile planning and donor identities; the final released membership/pins are in the public.3 receipt above. Use the
[distribution acceptance command](DISTRIBUTION_ACCEPTANCE.md) on reviewed
new staging profiles to check the complete selection, reproduce the assets
and exercise a current compatible installed Toolkit offline. The helper
records the tested wheel hash as evidence, without changing runtime
compatibility or granting source/scientific admission.

1. Use a scoped PR and record the preparation commit, source identities and item-specific rights basis. Use the same rules as Toolkit for squash-only PRs to `main`, strict successful Datapack CI checks, linear history and resolved conversations. Use a PR-only owner bypass and record independent exact-head review.
2. Prepare immutable resources. Pass schema and pack checks, replacement and offline replay tests, conversion-specific criterion checks, source notice inspection and clean installed Toolkit verification on Windows Python 3.11. Additional platform or Python-version checks are targeted to material compatibility changes.
3. Review the release inventory, per-file actual sizes, profile scope, independent scientific verification, licensing and Toolkit compatibility. Stage each version and index with `python -m tools.preparation.build_pack STAGED NEW_OUTPUT`. No uploads are performed by this command.
4. Obtain explicit owner approval for the admitted release. Confirm the selected exact `main` commit, tag guard and GitHub immutable release setting. Draft a release for that exact commit, attach each pinned versioned bundle and its index, record the SHA-256 of each index independently in the release acceptance record, and verify the draft attachments against that record. Publish only after the owner authorises the verified draft.
5. Treat the version, tag, checksums and assets as permanent. Publish corrected data under a new version with a changelog entry. Keep previously installed versions usable for replay.

Publishing is disabled by default. CI has read-only permissions and no publish job. The [owner redistribution decision](https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7254376356) records project-owner clearance for the discussed prepared numerical and spatial data; record it with the applicable original source terms and limits, not as a new publisher licence. Independent scientific verification and explicit release approval remain required. Keep originals in authorised reference storage, outside this repository and release artifacts.

Every public profile must include the generated `THIRD_PARTY_NOTICES.md` in its delivered folder, the complete applicable original source notices, and the exact public publisher source links for users to obtain the unmodified data. The public build checks the generated index, pinned notices and per-resource transformation disclosures (including value changes, metadata, preservation and verification); see [the preparation instructions](PROVENANCE.md#delivered-folder-source-directory).

[Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) · [Programme assignment #28](https://github.com/Chain-Frost/pmp-toolkit/issues/28)
