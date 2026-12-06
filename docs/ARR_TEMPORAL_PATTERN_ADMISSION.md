# ARR temporal patterns — public-candidate admission checkpoint

## Scope and retained donor

PMP6-C owns Datapack [#19](https://github.com/Chain-Frost/hydrology-datapack/pull/19)
under [#17](https://github.com/Chain-Frost/hydrology-datapack/issues/17).
The [32-archive custody receipt](https://github.com/Chain-Frost/hydrology-datapack/pull/19#issuecomment-7439428787)
records independent verification of 80 CSV members, 831,120 increments at
source decimal precision, all AllStats cells, and byte-identical offline replay.
The 58,559 previous records and ordering are retained. The 563 additional
point metadata rows remain independent of the pattern table.

The [donor inventory](evidence/arr-temporal-patterns-donor-inventory.json)
reconciles the committed 30-archive receipt with the two verified WT_ECnorth
archives. All 32 distinct original archive URLs and hashes, 80 member hashes,
and the four payload sizes and hashes reconcile to the recorded totals.
It is a public-safe donor inventory, including the subsequently verified
sealed manifest identities; it is not a new public manifest, admission
decision or reviewed release inventory.

Use the unchanged authorised-local donor `0.1.0-arr.local.1 / arr-temporal-patterns`.
The donor archive, detached index and manifest digests are pinned in the
inventory. Preserve this version and the original archives outside Git.
No new source acquisition, scientific preparation or numerical conversion
is required. The four payloads total 1,317,477 bytes. The prepared tables
already use Zstandard; the existing pack builder uses ZIP_STORED.

## Transport and payload contract

At Datapack `65052ad17b962bb03601cc3dcdea124b59f469d6` and Toolkit
`b48fbc7bce9c4dff5ad15e7deccf9774877de62d` the v1 manifest schema blobs
match exactly (`60145151e0b3317b1aea78ac15f108e77918e018`).
[Datapack CI](https://github.com/Chain-Frost/hydrology-datapack/actions/runs/47530571484)
passed 261 pytest tests, GIS, lint and strict typing.
[Toolkit CI](https://github.com/Chain-Frost/pmp-toolkit/actions/runs/47530615973)
also passed. The shared format is nonspatial Parquet, with explicit
resource/schema pins and no new mandatory runtime dependency.

For both pattern tables the prepared Arrow columns are
`family`, `archive_code`, `source_member`, `source_row`, `event_id`,
`duration_minutes`, `timestep_minutes`, `region`, `aep_category`,
`area_km2` and `increments_percent`. The integer axes and source row are
int64, source identifiers and AEP category are strings, areal area is
float64 in km², and increments are variable-length float64 arrays in
percent. Point rows have null area; areal rows have null AEP category.
AllStats uses the same family/archive/member/source-row identity and
source-prefixed string fields with a sorted union of original headings.
Do not trim or rename member identities (including the space before
`.csv`), join on EventID alone, substitute one regional component for
another, normalize, resample, deduplicate or invent missing members.
Use explicit archive/component selection.

## Exact sealed manifest and installed-resource readback

The [owner-local manifest verification](https://github.com/Chain-Frost/hydrology-datapack/pull/19#issuecomment-7450206480)
and [PMP6-B installed readback](https://github.com/Chain-Frost/pmp-toolkit/pull/80#issuecomment-7450192063)
independently establish these exact identities. All resource versions are
`1.0.0`.

| Resource ID | Payload schema | Manifest path | Rows |
| --- | --- | --- | ---: |
| `arr.tp.point.patterns` | `arr.tp.point.patterns-v1` | `resources/point_patterns.parquet` | 14,400 |
| `arr.tp.point.allstats` | `arr.tp.point.allstats-v1` | `resources/point_allstats.parquet` | 14,963 |
| `arr.tp.areal.patterns` | `arr.tp.areal.patterns-v1` | `resources/areal_patterns.parquet` | 17,820 |
| `arr.tp.areal.allstats` | `arr.tp.areal.allstats-v1` | `resources/areal_allstats.parquet` | 17,820 |

The inventory records all source IDs in manifest order, paths, exact digests
and the three bound notice/evidence files. Each family binds 16 archive
sources and each table binds 20 CSV members. The two pattern tables contain
32,220 records; AllStats contains 32,783 records. The actual sealed archive,
index, manifest, notices and payloads were verified without rewriting any
files. The installed Toolkit wheel was built from tree
`2e618dd4df8efe7dbc951dc995b33c3fd8a9c754` at PR #80 head
`5fab1f9be655614cf8cd6907a0721a197f6e7471`, SHA-256
`cde2f42a4bc5370ad6aff3bb54b709d6a3ac8feb71e3c87dc28e8d797fcbf500`,
using Windows CPython 3.11.16 and PyArrow 26.0.1. The receipt records full
readback through `Registry.file_resource`; all four installed digests and
80 member bindings matched. This closes the original v1 installed-transport
gate for that reviewed wheel; the new v2 cutover wheel still needs the
coordinated final acceptance. Use these exact pins in PMP6-E.

## Rights and disclosure

The [Data Hub attribution statement](https://data.arr-software.org/about)
was checked on 6 December 2026: it identifies the data as Commonwealth
of Australia (Geoscience Australia), CC BY 4.0. The
[ARR copyright page](https://arr.ga.gov.au/copyright) also confirms
CC BY 4.0 for GA website material with stated exceptions, and requests
retaining accompanying notices. See the [source notice](ARR_TEMPORAL_PATTERN_SOURCE_NOTICE.md).
No conflicting source condition was identified in this bounded review.
The rights basis supports public redistribution of the four prepared
tables, retaining the source-specific conditions. The owner-local and installed-wheel receipts now confirm the delivered
notice and evidence bytes and all original source/member bindings. The
source notice includes the complete CC BY 4.0 legal text. The rights basis
is suitable for all four exact tables; preserve the notice and verification
bindings. The donor remains authorised-local; final item-specific public
admission and independent review of the actual new candidate are required.

Use the existing donor notice and verification documents where valid.
Verify the full original attribution, applicable disclaimer and CC BY 4.0
text, every unmodified publisher URL and archive/member fingerprint, and
resource-specific transformation disclosures. Describe CSV parsing,
typed representation, Zstandard compression and unchanged source values
at the verified decimal precision (not exact original CSV bytes).
AllStats fields are text with source identities, including unmatched
metadata. Explain blank trailing CSV padding and header parsing without
inventing value changes. No geographic transformation, normalization,
resampling, rounding of source increments or calculated interpolation is
part of the prepared tables. Reuse existing source and independent
comparison evidence, retaining the complete original source notices.
If a notice or disclosure needs a correction, change only the new
staging copy, record the reason and bind its new hash.

## Stage, review and hand over

The proposed public version is `0.1.0-public.5` with profile
`arr-temporal-patterns`, subject to PMP6-A coordinating version and scope
with the loss-rate owner. It is not reserved or published by this note. Following the in-place rename
under [#20](https://github.com/Chain-Frost/hydrology-datapack/issues/20),
new public candidates use paired generation 2 manifest/index metadata and
the strict `hydrology-datapack-` asset name. The sealed donor remains v1.
Coordinate final matching Toolkit transport and checked wheel before staging.

1. Reuse the completed authorised custody verification of the sealed donor detached index
   and archive SHA-256 against the inventory. Use
   the reference installer at the original donor checkpoint with the pinned index
   and archive in a new private root. Verify the installed manifest SHA-256
   and all its listed file digests. Confirm exactly four nonspatial Parquet
   resources, and match each filename, byte count and digest to the inventory.
   Compare the 32 original source entries and the 80 member hashes in
   their bound evidence; inspect actual notices and transformation records.
   The above owner-local receipt and donor inventory now establish these
   pins. Rehash during new staging, not a separate repeated acquisition,
   preparation or standalone donor verification campaign.
2. Make a new, separate staging directory. Copy only the manifest-listed
   files and manifest; do not copy installed-index.json, original source
   archives/CSV or private working evidence. Preserve the four payloads
   byte-for-byte, resource IDs/versions/schemas, source IDs and original
   source fingerprints. For the coordinated new pack version, select manifest schema_version 2;
   record distribution public and public-admitted resource rights only after the
   responsible reviewer has explicitly recorded the per-resource decision.
   Do not replace historical independent numerical verification with a
   packaging reviewer or label a private receipt public without inspection.
   Preserve the existing donor and historical source receipts unchanged.
3. Generate the delivered-folder source directory with
   `python -m tools.preparation.source_notices STAGED NEW_NOTICE_INDEX`
   as described in [provenance](PROVENANCE.md#delivered-folder-source-directory).
   Bind its new size/hash and any reviewed new notice/evidence hashes.
   Form a complete reviewed input inventory using the existing
   [distribution acceptance procedure](DISTRIBUTION_ACCEPTANCE.md#inputs-and-review-pins):
   exact target manifest digest, resource IDs, schema IDs and payload pins.
   The donor inventory in this PR is not a substitute for that input.
4. Coordinate the final compatible Toolkit commit/wheel and offline
   wheelhouse with PMP6-B. Run the existing Windows Python 3.11
   distribution acceptance on the new profile in a fresh output directory.
   It builds twice, verifies exact allowlists, hashes, source directory,
   manifests and installed registry inventory. Check actual stored ZIP
   members and PyArrow readback of the four installed resources through
   Registry.file_resource; compare their schemas/row counts and byte hashes
   to the donor without rewriting the tables. Record exact wheel/commit,
   environment, target archive/index/manifest hashes and reviewed inventory.
   Retain expected older-installer refusal; do not claim dev3 supports Parquet.
5. Arrange an independent reviewer other than the preparation/admission
   operator to inspect actual candidate bytes, original-source and member
   bindings, notices, rights decisions, exact PR head, version and wheel
   pins. Give PMP6-A the verified package and public-safe inventory, not
   raw archives. Keep draft/no release until the applicable gates pass.
   Production PyRORB/Ryan Tools integration belongs to PMP6-E; reuse the
   completed installed verification-adapter comparison (2,880 point and
   10,680 areal matches, 120 matching refusals), not another source campaign.

The round3 ABS overlay reports 99.998066% candidate temporal-pattern land
coverage and 148.681 km² uncovered nationally. These are screening results,
not geographic selection qualification. Preserve provider geometry,
gaps and overlaps, provisional datum and RFFE limitations. No geographic
admission, boundary repair or region precedence is added by this profile.

## Disposition

The preparation, original v1 transport review, receipt reconciliation,
exact manifest identities and actual donor readback are complete. The
owner-local custodian and PMP6-B verified the sealed donor and all delivered
notice and evidence bindings; preserve these existing receipts. This PR adds
the paired v2 transport for the renamed repository. New candidate staging, independent public admission, target
package pins and final compatible v2 installed acceptance remain required.
The authorised custody agent can stage using the established pins and
existing distribution acceptance tools once PMP6-A/B confirm the cutover
head and version. No repeated source preparation or broad numerical replay.
Keep #17 open for other hydrology resources. No new provider requests,
payload upload, merge or publication.
