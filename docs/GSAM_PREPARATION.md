# GSAM source preparation (Toolkit #19)

The candidate uses the owner-held October 2006 BoM GSAM media, version 1.
Keep the original media, readme, copyright and disclaimer, workbooks, maps,
worksheet images and official example geometries in local custody.
The local reference profiles carry the source notice and file-level
provenance. See the [item-specific admission disposition and resource
handoff](#pmp3-c--admission-and-immutable-resource-handoff-3-december-2026)
for the retained authorised-local status and exact remaining rights evidence. The guidebook cover photo
has a separate credit and is excluded from the payloads.
[GSAM media guide](https://www.bom.gov.au/water/designRainfalls/pmp/gsam_cd.shtml)
and [BoM copyright](https://www.bom.gov.au/copyright).

## Depth-area and design burst workbooks

The four files under `depth_area_data` are the coastal/inland by
summer/autumn combinations. Each has 91 area rows from 1 to 100,000 km²
and five depth columns for 24, 36, 48, 72 and 96 hours. Transfer every
numeric cell to `gsam.depth-area-v1` using its workbook, sheet and cell as
the locator. There are no missing cells in these four sheets. The source
axis beyond 40,000 km² is retained as evidence and requires separate
scientific qualification for use. The schema can preserve other historical
rows and missing cells, but this edition supplies only two seasons.

The design burst files under `temporal_distributions/standard_area_*`
supply eight standard areas per zone. Use the 3-hour incremental column
with `tools.preparation.temporal_patterns.prepare_percentages` before
encoding in the existing `pmp.temporal-v1` contract. Each of the 80
patterns sums exactly to 100.00% and the cumulative display agrees to
0.05 percentage points. Keep the source interval count, cumulative
fractions, source duration and cell range. The annual design patterns
apply to either winning moisture-season depth. The guide's Table 4.1
selects the nearest area with exact midpoint ties assigned upward.
A separate Calamine read verified all 1,820 depth cells and 80 serialized
design patterns produced from the XLS files.

The two pre-burst workbooks express increments as percentages of the
associated burst depth. Their totals depend on zone and duration and
are below 100%. They must retain an antecedent clock and must never
pass through the unit-mass design-burst converter. Inland has no 96-hour
pre-burst series. Pre-burst loading is outside this candidate's design
burst contract.

## Native grids

The guidebook §3 establishes that `gsam_taf.asc` is already function
modified. Prepare it directly alongside `epw_autumn.asc` using the
existing `tools.preparation.ascii_grid` converter at Float64 and the
owner-adopted EPSG:4283 metadata assignment. The archive has no projection
sidecars for these members. Preserve the original geometry, native centres,
precision and NoData. GDAL independently verified every Float64 value
and mask byte with `tools.verification.verify_grid`.

| Resource | Native positions | ASCII SHA-256 | GeoTIFF SHA-256 |
| --- | ---: | --- | --- |
| `bom.gsam.epw.autumn` | 65,362,025 | `14f49b8d7b439c0a949f2e19d105a69ba197808c7645302f3469534d6d3b5361` | `5293e51c74fe8bfdba8e33d075cb9c71380ecc1b19efb842e5a6101e4506b475` |
| `bom.gsam.taf` | 25,210,500 | `f9a91a33f8d0cedb0a3bd534a11b54e37d515eb9a6059af7b28e2ffad4a80228` | `765cf6c99445902bfc45dc14e7b0ada465bb3b186630e7923bda30afac32dc02` |

The [owner's CRS decision](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242712454)
applies to these grids. The TAF and EPW grids have different native extents.
Reuse the admitted annual EPW and the admitted vector profile payloads
byte-for-byte. Local profile manifests allow the runtime to select both
profiles under one version. The independent GDAL verification here concerns
the two new rasters. Retain the prior annual verification and A/B mean
residuals from [Toolkit #27](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242997526).

## Prepared resource identities

| Resource | SHA-256 |
| --- | --- |
| `gsam.depth-area.coastal` | `714f34488a2383903eedef2a65924acdf4b4694f6b78f1441569ac60c348f933` |
| `gsam.depth-area.inland` | `cdcfcf39f48a6de535088b69f7b936274f45e963e4dea62b9cfc62e2e7038e85` |
| `gsam.temporal.coastal` | `ee05d0d14b470d52885bf17632597c4f3b67382cdfc290eace805d5c0583ac98` |
| `gsam.temporal.inland` | `ea1c5d7b7055a2cda21ffa0d923cd4fbecb9652e08efc406645dfa259e7bc1f2` |
| `bom.epw.annual` (reused) | `447f171688aa69daf5e3e012b13297dc2ed9f95d1f6cd52830aaa19b6b72e6de` |
| `bom.pmp.method-zones` (reused GeoPackage) | `85032e6323a498a5869a451d44f4b5de82610415b4328ad1e49905a94a96b3a6` |

The local `0.1.0-local.gsam.1` profiles were built with the standard
`build_pack` path. See Toolkit #19 for the profile identities, scientific
replay and remaining admission decisions. Local source and derivative
files remain outside Git.

## PMP3-C — admission and immutable resource handoff (3 December 2026)

This record supplements the original preparation evidence; it does not
rebuild or admit a pack. The earlier [PMP2-F receipt][replay] records the
independent comparison of both native raster populations (values and masks),
all 1,820 workbook depth cells and all 80 design patterns, deterministic
pack reproduction, and isolated owner-local Windows 3.11/3.14 replay.
The [final validation receipt][validation] records the original software
checks. Those results apply to the pinned historical artifacts, not a new
Toolkit build. The [owner disposition in Toolkit #19][issue19] cancels
dedicated investigation of the recorded small area, EPW, initial-depth and
rounding residuals; keep the original criteria and observations without
tuning. Independent ordinary-domain scientific review remains separate.

### Source-rights basis and exact scope

Publisher: Bureau of Meteorology, Commonwealth of Australia. Edition:
October 2006 GSAM version 1 media. The retained guidebook SHA-256 is
`4de45df36b7583eca6b38a81b150b8151c6d496b9b10ca088389d3d7143d04b7`
([Toolkit qualification record][qualification]). The official [design
rainfall source listing][source] links the [unmodified GSAM archive][archive]
(named `GSAM_CD_Oct_06.7z`) and lists its guide, datasets and patterns.
The [edition-specific media description][media] identifies the October
2006 product. These are original-source locators, not proof of the identity
or licence of every downloadable member. The source listing's CC BY 4.0
statement refers to material on that page; the [BoM copyright notice][copyright]
requires checking applicable content-specific terms. The public archive
link could be identified, but its binary contents and enclosed notice
could not be inspected in this session. The held-edition notice was
previously inspected and retained by the owner-local preparer.

The [29 November project-owner clearance][owner29], [1 December exact
20-resource scope][owner1] and [owner-confirmed resolution of those
source-specific conditions][ownerresolved] remain effective for the
already-admitted resources. In particular, the GSAM-derived annual EPW
and method-zone GeoPackage are already covered. The December 1 decision
resolved the specified 16 holdbacks, not every other member of the 2006
GSAM media. The six additional resources below were not in that inventory.
Apply the existing owner support for BoM redistribution subject to actual
source rights, including all original notices. No new general clearance
campaign or reconsideration of the public.3 decision is required.

**Disposition:** the six new exact payloads are authorised-local for
retained owner-controlled preparation and candidate verification, as
recorded in [Datapack #15][previous-admission] and [Toolkit #19][replay].
They are proposed for separate onward redistribution only if the actual
source-specific terms or existing owner-held resolution cover the named
members and derived representations. No new public or commercial-use
grant is inferred. No new public release is needed to review or integrate
authorised-local calculation software.

| Resource | Format / schema | Exact source member or retained member group | Transformation and independent evidence |
| --- | --- | --- | --- |
| `bom.gsam.epw.autumn` | GeoTIFF / `bom.native-grid-v1`; mm | `epw_autumn.asc`; parsed ASCII SHA-256 in native-grid ledger above | Lossless Float64 tiled GeoTIFF; EPSG:4283 assignment only; all 65,362,025 native positions and masks independently verified. |
| `bom.gsam.taf` | GeoTIFF / `bom.native-grid-v1`; dimensionless | `gsam_taf.asc`; parsed ASCII SHA-256 in native-grid ledger above | Already modified under guide §3; no additional factor modification. Lossless Float64 tiled GeoTIFF; EPSG:4283 assignment only; all 25,210,500 native positions and masks independently verified. |
| `gsam.depth-area.coastal` | JSON / `gsam.depth-area-v1`; mm | Two coastal summer/autumn XLS files in `depth_area_data` | 910 numeric depth cells; exact source nodes and cell locators; no rounding, fitting, filling or preparation interpolation. |
| `gsam.depth-area.inland` | JSON / `gsam.depth-area-v1`; mm | Two inland summer/autumn XLS files in `depth_area_data` | 910 numeric depth cells; same preservation rules, separate inland source. |
| `gsam.temporal.coastal` | JSON / `pmp.temporal-v1`; normalized fractions | Eight coastal standard-area design XLS files in `temporal_distributions/standard_area_*` | 40 design AVM patterns, 3-hour increments normalized into cumulative fractions using the existing preparation rule; source totals exactly 100.00%; no change of source clock or standard area. |
| `gsam.temporal.inland` | JSON / `pmp.temporal-v1`; normalized fractions | Eight inland standard-area design XLS files in `temporal_distributions/standard_area_*` | 40 design AVM patterns, same conversion and independent comparison, separate inland source. |

All six payload digests are listed above (including the two TIFFs in the
native-grid table). The exact per-workbook original names and digests, any
outer ZIP member paths, acquisition reference, and the notice file digests
must be transcribed from the existing sealed source records/manifest in
owner custody. The public receipts bind the manifest and payloads but do
not enumerate those individual workbook hashes. The group labels above
are not substitutes for exact per-member source records. Do not guess
names, claim the linked archive is byte-identical, download another edition
as a replacement, or rerun cell conversion to fill this metadata gap.
The same member-specific evidence is needed to determine whether the
existing 2006 media permission or a retained resolved term already covers
these two grids, four depth workbooks and sixteen design workbooks. Keep
their original source notices, any acquisition/permission correspondence,
example geometry and source or derivative bytes within authorised custody.

### Notices and transformation disclosure

For each of the six resources use the applicable retained original
copyright, licence/permission and disclaimer verbatim in the delivered
profile's `notices/` files, with source-specific credits, edition, exact
member/locator and hashes, and the official download/source links above.
Do not apply a CC BY label based solely on the download page or apply the
tooling licence to data. Exclude the separately credited cover photo.
The following statements describe the evidenced transformations for use
in the resource-specific [disclosure format](PROVENANCE.md#dataset-transformation-records):

- Both native grids: value treatment unchanged; ASCII parsed to Float64,
  lossless tiled TIFF, original precision, masks, centres, orientation,
  extent and NoData retained. The owner-approved CRS metadata assignment
  is not a proven publisher datum, transformation, resampling or warp.
  Keep the original bytes and original metadata. The TAF is already
  function-modified at source, not modified again during preparation.
- Both depth tables: value treatment unchanged; convert the two
  season-specific XLS tables for each zone to JSON nodes with original
  cell locators, integer duration seconds, area in km² and depth in mm.
  Preserve all source rows, values, precision and zone/season identity,
  including areas outside ordinary scientific limits. No gap filling,
  truncation, fitted curve, source rounding or interpolation; later
  runtime lookup policy is a separate scientific decision.
- Both temporal catalogs: value treatment changed in representation
  from incremental percentages to cumulative normalized fractions.
  The source increments total 100.00% for every pattern, so normalization
  does not change the storm proportions; retain original increments,
  total/divisor, cumulative column evidence, dry intervals, source
  duration, native 3-hour clock and standard-area axis. Binary64
  serialization only; no rebinning or time compression at preparation.
  Independent source/cumulative agreement is 0.05 percentage points;
  no automatic 12-hour or antecedent series is included.

These are disclosure drafts based on completed preparation, not a fresh
inspection of actual delivered notice bytes. Do not change the existing
sealed local profiles to retrofit a notice or metadata correction. Review
their existing bound evidence and generated or retained notice directory;
if later authorised publication requires changes, use a new reviewed
immutable profile only for the actual changed bytes and exact admission
scope. Follow [PROVENANCE.md](PROVENANCE.md) and [DISTRIBUTION.md](DISTRIBUTION.md).
Original source files are not distributed with the runtime. No new public
pack is proposed in this PR.

### Runtime contract and retained profile selection

The depth-area schema and structural validator agree with the
[Toolkit candidate decoder][decoder] at
`b612c7045e7dabdc9592a343f730cf61126b86a2`: same required field sets,
zone/season labels, strict integer seconds, positive finite binary64
area/depth, explicit missing reason, unique source nodes and evidence
strings. The format permits historical seasons and unavailable nodes;
the October 2006 edition supplies summer/autumn, and method applicability
and interpolation are enforced at calculation time. The existing
`pmp.temporal-v1` and `bom.native-grid-v1` contracts are reused, including
the already-modified TAF semantics. No schema or preparation change was
identified. The current merged compatibility policy applies: historical
`toolkit_versions` metadata records test history, not an install allowlist.
Supported envelope and payload schemas/formats, actual resource identity,
admission, integrity and scientific checks remain required.

| Retained profile | Archive SHA-256 | Trusted index SHA-256 | Manifest SHA-256 |
| --- | --- | --- | --- |
| `0.1.0-local.gsam.1/gsam` | `a1d48c9c6863d3cd5f35a99ac771c12635f9deee5af131052e16e6b89b4fe8f9` | `4d15083afd13dbfc41fcb2b0a407e9cfe65806b5ec8e108e137f2862622877d8` | `f5f9ee65ab885eae84f00f0c59e76ebd99977ac2463202567fbc97b4cca547f5` |
| `0.1.0-local.gsam.1/vectors` | `60352f10e0c0c2940825c2615795830a9464a6266e26ee9395e824e3a034f5fc` | `36bacfa91ce12ceea7ad6cfa4fb58509b8d01f86fb12dcc8c8fef23173f1bb14` | `38ba4a282202cfe6ee3c13b63c132e1550731097f739f7ec38f661bb4d0f283e` |

The `gsam` profile supplies the six new resources and shared
`bom.epw.annual` (GeoTIFF / `bom.native-grid-v1`, mm); the
`vectors` profile supplies `bom.pmp.method-zones`
(GeoPackage / `bom.pmp.method-zones-v1`, layer `pmp_zones`). The
shared payload digests above are unchanged public.3 donors. Verify
full actual manifest inventories, including any other resources/layers
and their admission, rather than infer membership from the GSAM subset.
The public.3 release receipt [pins the donor profiles][public3] and
tag `ef694013d6a346d6a424ed25d23b796a9a6060d6`. Public.3 remains unchanged.
Do not substitute GTSMR winter EPW, DAF or TAF for GSAM autumn or TAF.

PMP3-B/PMP3-D: request access through the existing owner-local PMP2-F
handoff, not by public upload. Match the trusted index, ZIP, manifest
and payload digests before installation; use both retained profiles in
one explicit version/root and verify the full inventories/notice
bindings. The Toolkit registry refuses mixed versions; do not combine
`public.3` with `local.gsam.1` within a RegistrySet. For a combined
transition/envelope requiring additional GTSMR/GSDM resources, identify
the actual required same-version profiles or separately pinned
assessment alternatives with PMP3-B; do not assume those resources are
present or change the sealed packs merely to match a software version.
Use existing verified donors, not independently reconstructed datasets.

The historical real-pack replay used Toolkit
`dce61da5146e5ada9efd86a42a1540a658587789`, wheel SHA-256
`f35271247f5a0c9952d7c8d6eeb1fd9894f49c3b871ff5675cb69e9b9057c3af`,
on Windows 3.11.16/3.14.6 ([receipt][replay]). Datapack
`0f0166f63be0157874dba342c855665604536fde`
passed [Windows CI][oldci] (244 pytest, three GIS checks).
The reconciled branch retains the main synthetic transport CI pin
`1f39cf77431017d7144783c2dc6718eca89dd7f6`; record the actual new
job, wheel digest and result on PR #15. This transport check is not
GSAM decoder acceptance of PMP3-B's final candidate. The single
focused installed GSAM replay belongs to PMP3-B after its final reviewed
commit/wheel is available; use the existing real-data controls and
record exact wheel, pack pins and applicable/refusal outcomes.
Do not repeat the two full-grid comparisons, workbook transcription,
cancelled precision investigations, or broad Toolkit campaign.

### Remaining evidence and review

Owner-local custodian: read the retained manifests/source ledger and
notice files, not a fresh source conversion. Verify exact per-member
names/digests for the four depth and sixteen design workbooks and
both grid archive/member bindings, actual original notice names/digests,
source URLs and applicable permission terms. Confirm the complete actual
profile memberships and existing transformation records. For each of the
six new payloads, record whether the applicable retained permission
already covers onward public distribution of this prepared form and
any commercial use; if it does not, state the precise unresolved term
or scope, not a blanket restriction on previously admitted data. Keep
restricted evidence and paths private and use a non-sensitive
hash-linked receipt at [Datapack #15][dp15] and [Toolkit #19][issue19].
If no further publication is proposed, the authorised-local disposition
is sufficient for software review; do not hold the software integration
on public publication. PMP3-D independently reviews the exact reconciled
commit and retained provenance; the owner retains release authority.

[replay]: https://github.com/Chain-Frost/pmp-toolkit/issues/19#issuecomment-7363938507
[validation]: https://github.com/Chain-Frost/pmp-toolkit/issues/19#issuecomment-7363985624
[issue19]: https://github.com/Chain-Frost/pmp-toolkit/issues/19
[qualification]: https://github.com/Chain-Frost/pmp-toolkit/blob/b612c7045e7dabdc9592a343f730cf61126b86a2/docs/GSAM_QUALIFICATION.md
[source]: https://www.bom.gov.au/water/designRainfalls/index.shtml
[archive]: https://www.bom.gov.au/water/designRainfalls/document/GSAM_CD_Oct_06.7z
[media]: https://www.bom.gov.au/water/designRainfalls/pmp/gsam_cd.shtml
[copyright]: https://www.bom.gov.au/copyright
[owner29]: https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7254376356
[owner1]: https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7292991260
[ownerresolved]: https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7295830241
[previous-admission]: https://github.com/Chain-Frost/pmp-datapack/pull/15#issuecomment-7363944561
[decoder]: https://github.com/Chain-Frost/pmp-toolkit/blob/b612c7045e7dabdc9592a343f730cf61126b86a2/src/pmp_toolkit/methods/gsam.py
[public3]: https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7296341904
[oldci]: https://github.com/Chain-Frost/pmp-datapack/actions/runs/47008201333
[dp15]: https://github.com/Chain-Frost/pmp-datapack/pull/15
