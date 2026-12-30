# Distribution and governance

Datapack is the canonical home of the prepared resources, conversion entry points and validation evidence. Toolkit owns the runtime registry and installer. Programme ownership follows Toolkit #28, #6 and #16. Scientific preparation and verification stay in #24 for numerical data, #25 for vectors and #27 for national rasters.

## Storage and design

Track small rights-cleared JSON and compact GeoPackages in Git alongside schemas and preparation code. Prefer exact values and typed axes. Prefer GeoPackage for GIS layers and losslessly compressed tiled GeoTIFF for national grids. Preserve values, NoData mask, cell centres, orientation and evidenced CRS. Validate full parity, representative window reads and memory separately under #27.

Store large GeoTIFFs and ready-to-use profile bundles as versioned GitHub Release assets. Keep generated bundles and large rasters outside Git history. Git LFS is initially disabled. GitHub currently blocks ordinary Git files over 100 MiB and allows up to 1,000 release assets under 2 GiB each. The v2 profile bundle limit is 1900 MiB. Split profiles by usable resource set if necessary. If one raster exceeds the cap, review a lossless delivery design with #6/#27 before changing its representation. [Git file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) · [GitHub Release limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

The same canonical bytes can be mirrored into a Toolkit wheel only by a reproducible build pinned to a cleared Datapack version and verified resource hashes. A normal wheel installation and calculations never run source conversion tooling.

## Synthetic size evidence

On Windows with Rasterio 1.5.2 and GDAL 3.12.2, two fictional 2048 × 2048 float64 rasters used 256 × 256 tiles and an identical explicit NoData mask. The smooth raster varied gradually by row and column. The noisy raster used seeded uniform random values. DEFLATE used floating-point predictor 3. Decoded values and masks matched exactly, and 128 seeded 64 × 64 window reads matched both inputs. One observed complete window batch took 0.030–0.031 seconds uncompressed and 0.123–0.161 seconds with DEFLATE, including file open and comparisons.

| Pattern | Uncompressed | DEFLATE |
| --- | ---: | ---: |
| Smooth | 33,555,340 bytes | 3,934,803 bytes |
| Noisy | 33,555,340 bytes | 29,485,920 bytes |

The smooth DEFLATE TIFF also passed local packaging, installation and re-verification as a 3,938,219-byte synthetic spatial profile with a 357-byte detached index. This shows how data regularity affects size. Keep TIFF compression inside the file and store TIFF members in the bundle. Review measured full-resolution output sizes, mask parity and realistic window performance under #27 before freezing the real profiles.

## Current distribution

The [verified v1.4.0 complete distribution](CONSOLIDATED_RELEASE.md#published-complete-zip-v140)
uses one ZIP for QGIS and offline Toolkit access to both profiles. The
[v1.3.0 baseline](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0)
and [v1.3.1 GSAM supplement](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1)
retain their pinned downloads for replay.

Use the [verified Toolkit pairing](https://github.com/Chain-Frost/hydrology-datapack/pull/23)
when qualifying the installer profile. Historical receipts describe earlier
formats and scopes. Preserve them as provenance when updating current
installation instructions.

## Review and release sequence

The [combined candidate inventory](DISTRIBUTION_CANDIDATE.md) records the
historical prepared-profile planning and donor identities; the final released membership/pins are in the public.3 receipt above. Use the
[distribution acceptance command](DISTRIBUTION_ACCEPTANCE.md) on reviewed
new staging profiles to check the complete selection, reproduce the assets
and exercise a current compatible installed Toolkit offline. The helper
records the tested wheel hash as evidence, without changing runtime
compatibility or granting source/scientific admission.

1. Use a scoped PR and record the preparation commit, source identities and item-specific rights basis. Use the same rules as Toolkit for squash-only PRs to `main`, strict successful Datapack CI checks, linear history and resolved conversations. Use a PR-only owner bypass and record independent exact-head review.
2. Prepare immutable resources. Pass schema and pack checks, replacement and offline replay tests, conversion-specific criterion checks, source notice inspection and clean offline verification with the installed Toolkit on a [suitable platform](DISTRIBUTION_ACCEPTANCE.md#platform-selection). A portable data-only supplement can use a supported non-Windows environment.
3. For new public complete distributions follow [one-merge publication](#one-merge-publication). Review CI's inventory, scope, independent scientific verification, licensing and Toolkit compatibility. Apply the [v2 naming guidance](CONTRACT.md#identity-and-storage).
4. The owner squash merge authorises staging and publication of the reviewed inventory. Actions binds it to the current main commit, verifies the draft and checks the immutable result. For a separately staged existing draft use the [legacy approval path](#publishing-a-verified-draft-through-an-approval-pr).
5. Treat the version, tag, checksums and assets as permanent. Publish corrected data under a new version with a changelog entry. Record the software and transport schema needed to replay each release.

Routine CI is read-only. Publication requires an explicit release merge. The [owner redistribution decision](https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7254376356) records project-owner clearance for the discussed prepared numerical and spatial data; record it with the applicable original source terms and limits, not as a new publisher licence. Independent scientific verification and explicit release approval remain required. Keep originals in authorised reference storage, outside this repository and release artifacts.

Every public profile must include the generated `THIRD_PARTY_NOTICES.md` in its delivered folder, the complete applicable original source notices, and the exact public publisher source links for users to obtain the unmodified data. The public build checks the generated index, pinned notices and per-resource transformation disclosures (including value changes, metadata, preservation and verification); see [the preparation instructions](PROVENANCE.md#delivered-folder-source-directory).

[Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) · [Programme assignment #28](https://github.com/Chain-Frost/pmp-toolkit/issues/28)

## One-merge publication

Ordinary changes do not publish data. A complete distribution carries the
27-resource baseline, the nine historical GSAM pre-burst series and the QGIS
viewer. Its one ZIP includes a verified offline Toolkit registry with two
configuration files. The Toolkit selects each pack version separately.
The original release manifests, notices and data stay in their respective
profile directories.

1. Supply a non-expired Actions artifact from a successful main push or
   main dispatch in this repository. At its root include `pmp-gis.qgs`,
   `complete/` and `bom-gsam-preburst/`. Each profile directory contains its
   public v2 `manifest.json` and exactly the listed files. The main push
   that adds the distribution builder verifies the published v1.3.0
   baseline and v1.3.1 supplement and retains `reviewed-release-source`.
   To recreate expired or interrupted preparation evidence, dispatch
   Datapack CI on main. Record the independent review and applicable
   source terms on the owning issue.
2. Use the owner CLI with the artifact ID, review URL
   and short release summary. Replace these illustrative values with the
   approved inputs.

   ```sh
   python -m tools.preparation.request_release 123456789 https://github.com/Chain-Frost/hydrology-datapack/issues/42 "Combine baseline and GSAM pre-burst data"
   ```

   The command allocates `vYY.M.D.N` using the Perth request date and the
   next revision after tags and drafts. An optional leading tag must match
   this allocation. The command checks immutable releases and rules, pins
   the artifact SHA-256 and opens a PR adding only the request file, for
   example `.github/distributions/v26.12.31.1.json`. Review and publication
   use that same version across midnight. Profile and schema versions stay fixed.
3. Review the source pin, admission evidence and Windows CI summary.
   CI checks both manifests and notice directories, validates QGIS paths,
   extracts the sole ZIP, verifies both Toolkit selections offline and records
   the proposed release notes and ZIP digest. The published-input replay
   retains the verified ZIP as a download with the same digest.
4. The owner squash merge authorises publication. Main CI repeats preparation.
   The publisher requires identical PR and main inventories, stages the
   verified ZIP by release ID, then verifies the immutable result and the
   latest-release pointer. The ZIP digest is in the release notes.

If publication is interrupted, inspect the release and rerun the failed
publisher on unchanged main. It can resume a complete matching draft or
verify a matching public release. Stop for partial or conflicting assets,
expired evidence or superseded main. Release assets and tags are immutable.

## Publishing a verified draft through an approval PR

[Issue #27](https://github.com/Chain-Frost/hydrology-datapack/issues/27)
tracks activation. The ordinary CI workflow remains read-only. The separate
[publisher](../.github/workflows/publish.yml) never stages, uploads, moves
a tag or builds software. It can publish only an existing standard draft.
There is no approval file in the implementation change.

### One-time repository decision

On 21 December 2026 the owner authorised the Actions job token for
ongoing publication. Only tag creation rule 28281885 was disabled.
Other writers can also create new version tags. Main 28281882 retains
strict Windows CI and PR requirements. Rule 28281884 blocks updates,
force pushes and deletion of version tags without bypass. Immutable
releases remain enabled. See [the decision and verification](https://github.com/Chain-Frost/hydrology-datapack/issues/27).

Prefer a release identity installed only for this repository and explicitly
allowed on the creation rule if the administrator can provision one. No
such identity was verified at activation. That alternative would need a separately
reviewed token integration. Do not assume the default Actions token is
available as a selectable actor. This implementation uses the job token
and refuses to publish while 28281885 is active.

Obtain fresh owner approval before re-enabling automation after rollback. In Settings → Rules → Rulesets, inspect
inherited and repository rules and save the current configuration. For
the job-token option, set **only** “Owner approval for version tag creation”
(28281885) to Disabled. This also permits other writers with tag creation
rights to create new version tags. Review collaborators, apps and other
write workflows before accepting that exposure. To roll back, restore
Active with the original owner-only actor, then repeat the readback.
Never weaken main, tag immutability or immutable releases.

Before authorising a release, check immutable releases in repository
settings and confirm the rule details as an administrator. The job token
may not see bypass actors or have administration read access. Retain
the administrator readback with the decision. These are optional CLI
equivalents for an authorised administrator.

```sh
gh api 'repos/Chain-Frost/hydrology-datapack/rulesets?includes_parents=true'
gh api repos/Chain-Frost/hydrology-datapack/rulesets/28281882
gh api repos/Chain-Frost/hydrology-datapack/rulesets/28281884
gh api repos/Chain-Frost/hydrology-datapack/rulesets/28281885
gh api repos/Chain-Frost/hydrology-datapack/immutable-releases
```

### Existing draft publication

1. Stage once using the approved preparation path. Independently review the
   exact bytes, source rights, notices, method limits and release notes.
   Record the successful source main-push CI and asset verification runs,
   including their attempts and the successful readback job and step.
   Keep the source commit fixed even if main advances.
2. In a reviewed PR add the inventory and exact UTF-8 notes under
   `.github/releases/`. See the [1.3.0 inventory](../.github/releases/v1.3.0.json).
   Include the release ID, source, title, tag, note hash, evidence and approval
   links and every attachment ID, filename, byte count and SHA-256. The
   inventory alone cannot publish anything. Review notes as bytes including
   the final newline. Retain the linked evidence even if CI logs expire.
3. After the administrative and owner checks, create a separate same-repository
   PR authored by the owner. Add exactly one new regular file named
   `.github/approvals/vMAJOR.MINOR.PATCH.json`. The example is a template.
   Replace the tag, the current main SHA and the SHA-256 of the inventory
   file from that parent. Use the owner account to squash-merge only after
   independent review. This merge is the instruction to publish. If the
   base moves before merge, reassess and update the approval first.

```json
{
  "publish": "vMAJOR.MINOR.PATCH",
  "record_sha256": "<64 lowercase hex digits>",
  "parent": "<40 lowercase hex digits>",
  "immutable_releases_checked": true,
  "tag_immutability_no_bypass_checked": true
}
```

4. Successful main CI triggers read-only selection. The publication job
   repeats the checks, compares the unique release and downloads all
   attachments by ID, then rechecks main, tag and asset state. Only this
   job can change the draft flag. It verifies public downloads without
   credentials and checks the signed release and each asset. Copy the
   workflow summary, tag URL and publication run URL into the owning
   issue. Update the primary README download only after successful public
   verification. No workstation or manual dispatch is needed for this path.
5. If interrupted, inspect the actual release state. Retry the publisher
   on the same approval commit while it remains main. A matching public
   release goes through verification only. A missing or partial draft,
   altered inventory, expired evidence, conflicting tag or changed main
   requires investigation. Do not recreate assets, move tags, edit a
   merged approval or bypass protections. A new decision following a
   superseded approval requires a reviewed recovery plan.

Run `python -m pytest tests/test_release.py` for synthetic publication
and recovery tests. The read-only 1.3.0 workflow checks the committed
inventory and original CI evidence before publication. A read-only token
cannot reliably enumerate drafts. The publication job obtains a fresh
authenticated download before any write.
