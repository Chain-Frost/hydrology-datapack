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

The [latest release](https://github.com/Chain-Frost/hydrology-datapack/releases/latest)
lists the direct ZIP first, followed by the separate sealed Toolkit installer,
detached index, project configuration and checksums. The
[v1.2 bundle](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.2.0)
remains available for pinned installations.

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
2. Prepare immutable resources. Pass schema and pack checks, replacement and offline replay tests, conversion-specific criterion checks, source notice inspection and clean installed Toolkit verification on Windows Python 3.11. Additional platform or Python-version checks are targeted to material compatibility changes.
3. Review the release inventory, per-file actual sizes, profile scope, independent scientific verification, licensing and Toolkit compatibility. Stage each version and index with `python -m tools.preparation.build_pack STAGED NEW_OUTPUT`. No uploads are performed by this command.
   Apply the [v2 profile naming guidance](CONTRACT.md#identity-and-storage) to new profiles and use the [release-note template](RELEASE_NOTE_TEMPLATE.md) to document the reviewed assets and software pairing.
4. Obtain explicit owner approval for the admitted release. Confirm the selected exact `main` commit, tag guard and GitHub immutable release setting. Draft a release for that exact commit, attach each pinned versioned bundle and its index, record the SHA-256 of each index independently in the release acceptance record, and verify the draft attachments against that record. Publish only after the owner authorises the verified draft.
5. Treat the version, tag, checksums and assets as permanent. Publish corrected data under a new version with a changelog entry. Record the software and transport schema needed to replay each release.

Routine CI is read-only. Publication requires the separate approval process below. The [owner redistribution decision](https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7254376356) records project-owner clearance for the discussed prepared numerical and spatial data; record it with the applicable original source terms and limits, not as a new publisher licence. Independent scientific verification and explicit release approval remain required. Keep originals in authorised reference storage, outside this repository and release artifacts.

Every public profile must include the generated `THIRD_PARTY_NOTICES.md` in its delivered folder, the complete applicable original source notices, and the exact public publisher source links for users to obtain the unmodified data. The public build checks the generated index, pinned notices and per-resource transformation disclosures (including value changes, metadata, preservation and verification); see [the preparation instructions](PROVENANCE.md#delivered-folder-source-directory).

[Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) · [Programme assignment #28](https://github.com/Chain-Frost/pmp-toolkit/issues/28)

## One-merge publication

Ordinary changes do not publish data. For a new distribution, start with
an independently qualified, redistribution-cleared public complete profile
and a reviewed QGIS viewer. Scientific preparation, rights and admission
decisions remain upstream. Keep the evidence on the owning issue.

1. Supply a non-expired Actions artifact from a successful main push or
   main dispatch in this repository. Upload the contents of a clean
   directory with `actions/upload-artifact`. At its root include
   `manifest.json`, exactly its listed files at their relative paths and
   `pmp-gis.qgs`. Use the v2 public complete profile. Exclude private
   inputs, enclosing folders, extra ZIPs and installation receipts.
2. Use the owner CLI to generate the release PR. Supply the distribution
   tag, artifact ID, review URL and short release summary. For example,
   replace these illustrative values with your approved inputs.

   ```sh
   python -m tools.preparation.request_release v1.4.0 123456789 https://github.com/Chain-Frost/hydrology-datapack/issues/42 "Update the complete profile"
   ```

   The command reads the artifact SHA-256, creates a branch from current
   main and adds only `.github/distributions/v1.4.0.json`. No new token or
   repository permission is required. The distribution version may differ
   from the profile version. Always advance the distribution version.
3. Review the source pin, admission evidence and Windows CI summary.
   CI checks the public manifest, notices, profile files and QGIS paths,
   builds both archives and the detached files, tests the actual Toolkit
   installation and reports the release text and five hashes.
   The owner squash merge authorises publication. No second PR is needed.
4. Main CI repeats preparation. The publisher requires matching PR and
   main inventories and the current successful main push. It downloads the
   exact main artifact, creates a draft, verifies all five files by ID and
   publishes through the existing immutable release checks. The run summary
   records the IDs and hashes. Release notes provide versioned links,
   checksums and install commands. The README follows GitHub's latest
   standard release and retains the pinned v1.3.0 direct download.

If publication is interrupted, inspect the release and rerun the failed
publisher on unchanged main. A complete matching draft can resume. A
matching public release receives verification only. Stop for partial or
conflicting assets, expired evidence or superseded main. Never replace an
asset or move a tag. Keep the archived approval procedure below for
already staged drafts such as v1.3.0.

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

### Routine publication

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
