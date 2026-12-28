# GSAM source preparation (Toolkit #19)

The candidate uses the owner-held October 2006 BoM GSAM media, version 1.
Keep the original media, readme, copyright and disclaimer, workbooks, maps,
worksheet images and official example geometries in local custody.
The local reference profiles carry the source notice and file-level
provenance. See the [item-specific admission disposition and resource
handoff](#pmp3-c--admission-and-immutable-resource-handoff-3-december-2026)
for the historical authorised-local status, and the [PMP4-D owner-confirmed
broader-use disposition](#pmp4-d--broader-use-disposition-4-december-2026)
for current admission and packaging. The guidebook cover photo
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

**Historical checkpoint.** The source-rights hold below is superseded for
these exact six prepared representations by the [4 December owner
confirmation][owner4]. The sealed local.gsam.1 manifests and their
historical authorised-local markings remain unchanged.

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
statement refers to material on that page. The [BoM copyright notice][copyright]
limits default website use to personal or internal use and excludes onward
supply and commercial use unless other terms apply. The owner-local readback
verified the physical-media copy and its nested grid archives. Byte equivalence
to the linked public archive is unestablished.

The [29 November project-owner clearance][owner29], [1 December exact
20-resource scope][owner1] and [owner-confirmed resolution of those
source-specific conditions][ownerresolved] remain effective for the
already-admitted resources. The GSAM-derived annual EPW, both geometry
layers in the shared GeoPackage and the applicability-rules JSON were
verified against the retained public.3 donors. The December 1 decision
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

The owner-local readback matched all 22 source SHA-256 bindings to the
actual media: four depth XLS files, sixteen design AVM XLS files and
two ASCII members. The grid source records name the outer ZIPs and
carry the inner ASCII digests. The owner-local receipt records both
levels, the exact media-relative member locators, source IDs and original
filenames. The two ASCII hashes also match the native-grid ledger above.
The exact receipt and original media are held with the PMP2-F handoff.

For each row below, owner-controlled internal preparation and verification
are authorised-local. Commercial use of each prepared resource and onward
redistribution of that representation are held pending the scope shown.
The retained October 2006 media notice identifies Commonwealth copyright and
requires both the copyright and disclaimer with any distribution. The
disclaimer describes the guide's scope, excludes BoM liability and puts
responsibility for the resulting estimates with the user. The notice does
not expressly grant commercial use or onward supply of the prepared
representations. The previously resolved public.3 inventory does not cover
these six payloads.

| Resource | Onward redistribution scope unestablished | Commercial-use scope unestablished |
| --- | --- | --- |
| `bom.gsam.epw.autumn` | Supply of the autumn EPW member as Float64 GeoTIFF with assigned CRS | Commercial use of that prepared autumn EPW grid |
| `bom.gsam.taf` | Supply of the already-modified GSAM TAF member as Float64 GeoTIFF with assigned CRS | Commercial use of that prepared GSAM TAF grid |
| `gsam.depth-area.coastal` | Supply of both coastal seasonal XLS series as exact JSON nodes | Commercial use of the prepared coastal table |
| `gsam.depth-area.inland` | Supply of both inland seasonal XLS series as exact JSON nodes | Commercial use of the prepared inland table |
| `gsam.temporal.coastal` | Adaptation and supply of eight coastal design AVM XLS series as cumulative normalized fractions | Commercial use of the prepared coastal catalogue |
| `gsam.temporal.inland` | Adaptation and supply of eight inland design AVM XLS series as cumulative normalized fractions | Commercial use of the prepared inland catalogue |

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

The readback verified the sealed notice extract against the original
October 2006 media readme and confirmed the source-notice and verification
bindings in both manifests. The full media readme and detailed preparation
JSON remain in the owner-local evidence. The sealed GSAM profile includes
the notice extract, a third-party notice index and the preparation summary.
The six disclosures above document the specific transformations behind
the manifests' generic conversion metadata. Any future authorised public
profile should bind the detailed applicable disclosures and notices in a
new reviewed immutable version. Follow [PROVENANCE.md](PROVENANCE.md) and
[DISTRIBUTION.md](DISTRIBUTION.md).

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

Both profile manifests have schema version 1 and record the resources
listed below as authorised-local within `0.1.0-local.gsam.1`. The six new
resource versions are `0.1.0-local.gsam.1`. The four reused resource
records retain version `0.1.0-public.3` and match their admitted donor bytes
and source bindings.

| Profile | Reused resource | Format / schema | Layer |
| --- | --- | --- | --- |
| `gsam` | `bom.epw.annual` | GeoTIFF / `bom.native-grid-v1` | |
| `vectors` | `bom.pmp.method-zones` | GeoPackage / `bom.pmp.method-zones-v1` | `pmp_zones` |
| `vectors` | `bom.gsdm.duration-limits` | GeoPackage / `bom.gsdm.duration-limits-v1` | `gsdm_limits` |
| `vectors` | `bom.pmp.applicability-rules` | JSON / `bom.pmp.applicability-rules-v1` | |

The two vector layer resources share the GeoPackage digest above. The
applicability rules JSON SHA-256 is
`3e88d37ca42c491f678c2d5e1b49e83d84e812c4435c38510328b483873eab3f`.
The local profiles hold seven and three resources respectively. Their
23 and 12 source records are manifest-bound. The public.3 receipt
[pins the donor profiles][public3] and tag
`ef694013d6a346d6a424ed25d23b796a9a6060d6`.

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

### Remaining review

The owner-local manifest, source and notice readback is complete. The
six new payloads remain available for authorised-local software review.
Any future public or commercial admission requires source terms that cover
the exact prepared representations above. PMP3-B owns the single
focused installed replay on its final reviewed Toolkit wheel. PMP3-D
reviews the final exact revisions and that replay receipt. The owner
retains release authority.


## PMP4-D — broader-use disposition (4 December 2026)

The merged ordinary GSAM acceptance and the PMP3-C owner-local admission
are complete; see the [merged qualification and acceptance receipt][merged19].
This follow-up does not reopen either. The 29 November project-owner
clearance and 1 December resolution covered the discussed public.3
selection. In the initial PMP4-D review, broader rights for the six
additions remained unestablished. The official [design rainfall
listing][source], [GSAM archive][archive], [edition description][media],
[BoM copyright][copyright] and [catalogue licensing guidance][catalogue-terms]
are source/terms references, not by themselves a grant of commercial
use, preparation/adaptation or onward supply. Public binary/member
equivalence to the retained media remains unverified.

**Current disposition — owner-confirmed.** On 4 December the owner
expressly confirmed that the existing permission covers these six
additional prepared resources, in response to the exact commercial-use,
adaptation and onward-distribution scope question. See the [recorded owner
confirmation][owner4]. This resolves the historical broader-use hold on
the same owner-attested basis as the 1 December public.3 resolution. It
does not constitute independently inspected publisher correspondence, a
new blanket licence, an open-data designation, or a grant covering other
members or original archives.

| Exact resource | Prepared representation covered | Commercial engineering use and onward distribution |
| --- | --- | --- |
| `bom.gsam.epw.autumn` | Autumn EPW Float64 GeoTIFF, EPSG:4283 assignment only | Owner-confirmed, subject to actual applicable conditions |
| `bom.gsam.taf` | Already-modified TAF Float64 GeoTIFF, EPSG:4283 assignment only | Owner-confirmed, same conditions |
| `gsam.depth-area.coastal` | Two coastal seasonal XLS series as exact JSON nodes | Owner-confirmed, same conditions |
| `gsam.depth-area.inland` | Two inland seasonal XLS series as exact JSON nodes | Owner-confirmed, same conditions |
| `gsam.temporal.coastal` | Eight coastal design AVM XLS series as cumulative normalized fractions, original clock | Owner-confirmed, same conditions |
| `gsam.temporal.inland` | Eight inland design AVM XLS series as cumulative normalized fractions, original clock | Owner-confirmed, same conditions |

All six are cleared at the source-condition disposition stage for
preparation of a new separately distributed public candidate, subject to
independent admission/package review and separate release approval.
Retain internal-use availability and the existing authorised-local seals.
Do not rewrite their rights fields, apply a CC BY label solely from the
download page or apply the software licence to data. Scientific
qualification and engineering adoption remain separate.

Reuse the [PMP3-C admission receipt][admission15] and [independent
readback][readback15]. Private evidence SHA-256:
`fe87bed933725d2e1bde6cc83d10bcf3a08c45cf9d2891358e9c38ce1ef16877`;
original readme SHA-256:
`bf14b181f3b021b8a005d0e4bb22bea7c14cf25455636c0d7377bdccc789495d`;
bound notice extract SHA-256:
`afaff6204e272c228c0dc1f813d6c0bae8c1fba290372bb6a2ba37efc094f5ea`.
Use the exact 22 member locators and digests, including nested archive
bindings. Keep actual applicable permission/conditions and any supporting
correspondence in authorised custody. No additional general owner
confirmation, publisher contact or numerical replay is required absent
genuinely new conflicting evidence. The earlier contemplated request
for source-rights clarification is superseded. Delivered notice and
manifest inspection is still required for the new public candidate.

### PMP4-C resource selection and conditional assembly

The guide-documented conditional WA pairing is Inland GSAM / Coastal
GTSMR, not an accepted transition workflow, automatic national rule or
ordinary WA Inland duration/area grant; see the
[merged qualification][merged-qualification]. Use separate, explicitly
pinned method contexts first: the sealed local.gsam.1 GSAM and vectors
profiles above; the independently verified public.3 GTSMR, spatial and
vectors profiles from [the public receipt][public3]. Preserve both method
result identities when comparing alternatives. The [registry][registry]
rejects mixed versions in one RegistrySet. Public admission is not
required for authorised-local transition development.

If PMP4-C establishes a single-registry requirement for this specific
pairing, the minimal additional native-depth resources beyond the
retained seven GSAM and three vector records are the public.3
`gtsmr.depth-area.coastal-annual`, `bom.gtsmr.daf` and
`bom.gtsmr.taf`; add `gtsmr.temporal.coastal` only for an actual GTSMR
design-burst requirement. The annual EPW is already the verified shared
donor; include it once. Manual factors do not require the additional
native grids. No winter, GSDM anchor, climate or other-zone data is needed
merely to compare the bounded preliminary alternatives. Extend only on a
reviewed concrete route requirement. Keep the shared vectors and rule
bindings intact. Use the existing public.3 GTSMR and spatial donor pins
in the receipt, retain resource versions and exact payload bytes,
source/notice/evidence bindings, and stage any combined profile set
under a new unused authorised-local pack version. Rebuild transport
metadata only. Do not modify an existing seal, loosen registry consistency,
or reconvert sources. No combined pack has been requested or built here;
confirm the actual route with PMP4-C before assembly.

### Public candidate selection and verification

The source-condition decision is affirmative for all six. Prepare the
separate ordinary GSAM selection: six unchanged additions and the
shared annual EPW in `gsam`, and the existing three-resource `vectors`
profile under the same new immutable pack version. The target is ten
resources across two profiles, retaining public.3 as-is. Select an
unused version before building; do not create a tag or release. A
combined GTSMR selection is not needed solely for separately pinned
method contexts.

Only new staging manifests may use the public distribution class and
public-admitted resource rights after applicable notice and
source-condition review. Preserve the resource IDs, schemas, prepared
bytes and source bindings. Use the reviewed target manifest hashes and
all ten expected resource digests in a new distribution inventory.
The sealed local profiles keep their historical admission fields.

For a new authorised staging selection, preserve every prepared digest
in the ledgers, exact source locators/digests (including nested members)
and original copyright/disclaimer; bind actual applicable permission
and constraints, and the detailed resource transformation records
above. Use the existing source-notice generator, review its original
links and bind the generated index in the manifest. Preserve the
GeoPackage layer associations and rule hash. Independently check
notice text and each source/resource binding, manifest, ZIP and trusted
detached index hashes, reproducible packaging and offline Windows
Python 3.11 installation of the selected profiles using the current
reviewed Toolkit wheel; coordinate any runtime check with PMP4-C.
Follow the existing [distribution acceptance](DISTRIBUTION_ACCEPTANCE.md)
and release sequence. Unchanged payloads do not require another full
grid/workbook/scientific replay. No tag, upload, public release or
change to the existing seals is authorised by this disposition.

### Staged public.4 candidate (5 December 2026)

The owner-local candidate is `0.1.0-public.4`, with seven GSAM resources
in `gsam` and three shared vector resources in `vectors`. The ten
resource hashes match the sealed `local.gsam.1` profiles above. The annual
EPW, both GeoPackage layers and the applicability rules also match the
published `public.3` donors, including their source and notice bindings.
The reused resources retain their `0.1.0-public.3` resource versions and
the six additions retain their `0.1.0-local.gsam.1` resource versions.
Both new manifests use the same `0.1.0-public.4` pack version.

The original copyright and disclaimer were copied byte-for-byte.
The new GSAM evidence document binds the [owner-confirmed permission][owner4],
the exact source links, and all six transformation disclosures. It records
both outer ZIP and inner ASCII hashes for the autumn EPW and already-modified
TAF, clarifying that the corresponding manifest source digests identify
the inner ASCII. The 22 member records match the retained admission
receipt. The original GDAL and workbook verification is embedded in the
bound Markdown evidence to fit the v1 file allowlist. Reused
transformation evidence is byte-identical to the public.3 donor evidence.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `gsam` manifest | 29,757 | `25d330ea311cf48b9c6929545112fcb0e3b8b0fed6c4bfc8857d5828d3772b12` |
| `gsam` notice index | 31,681 | `a2865d1c378e7cb6094cd8010a0d8f6c2f4e819d8f154d98717a0378f6ca226e` |
| `pmp-datapack-0.1.0-public.4-gsam.zip` | 147,536,624 | `abc7c7f8b50e5a2099a0d87d81e814ead669eace7f162772b499d84586cd8292` |
| `pmp-datapack-0.1.0-public.4-gsam.index.json` | 347 | `c83985074ba2a3c78b90d83936d5c984e59de6e3bb90d1601723fa7ce145ccaa` |
| `vectors` manifest | 18,280 | `3bc74334fef07bdc825d2cf137da0a1c1115fee0a2b102bbe3a95fa3ea72ae8b` |
| `vectors` notice index | 22,023 | `a106aeba960968d3f19659fb04432b3568a5b1493d9ed0559395c1644e4f7eff` |
| `pmp-datapack-0.1.0-public.4-vectors.zip` | 5,151,509 | `e4cd272a5adde26326a347cedb27f025bd5c9c36c590ee245f05d07cce89f65c` |
| `pmp-datapack-0.1.0-public.4-vectors.index.json` | 351 | `de39490b1c9cd21f7a7ec3e8e608784934b5c21931c9dc48c74d6f76d42e847b` |
| `reviewed-inventory.json` | 2,131 | `cf5acda090fcddd22ad0e8eee19d03cda0e2c868922dff48b5765cd85a2fcfc7` |
| `distribution-acceptance.json` | 12,565 | `75f0388bc4b23764b8f92ed15da8dc3b542e80005e471e7b3c195c3d17ece561` |

Distribution acceptance passed on Windows CPython 3.11.16 using the
procedure at Datapack `7a548933d20aab1b95354ac8ee3462a1c0571b9e`
and the Toolkit `0.1.0.dev2` wheel from
`0c388460ecba593a82e8d4e572b4062c52e27bbd`, 168,920 bytes,
SHA-256 `abeb151041f41cfe516e37e562e20c12c57762945f3da5b4219e9997e8cab8d9`.
The wheel matches the [independently reviewed GSAM build][gsam-wheel-review]
and the [post-merge artifact readback][gsam-wheel-readback].

The procedure verified manifest and resource pins, source notices and
transformation records, byte-identical repeat builds of both ZIPs and
detached indices, and offline installed Toolkit inventory. Offline
checks exercised repeat installation, source notices, JSON lookups and
same-version registry resolution. Archive readback verified all 21
manifest-listed files against their digests. This run reused the
existing scientific qualification and performed no scientific preparation
or replay.

The artifacts and receipts are retained in owner-local custody.
Independent package review is coordinated through PMP4-A in
[Datapack #16][public4-pr]. Publication requires separate owner approval.

[gsam-wheel-review]: https://github.com/Chain-Frost/pmp-toolkit/pull/68#pullrequestreview-6171548367
[gsam-wheel-readback]: https://github.com/Chain-Frost/pmp-toolkit/issues/1#issuecomment-7387629064
[public4-pr]: https://github.com/Chain-Frost/pmp-datapack/pull/16

[owner4]: https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7397083620
[catalogue-terms]: https://www.bom.gov.au/metadata/catalogue/license.shtml
[merged19]: https://github.com/Chain-Frost/pmp-toolkit/issues/19#issuecomment-7387630393
[merged-qualification]: https://github.com/Chain-Frost/pmp-toolkit/blob/0c388460ecba593a82e8d4e572b4062c52e27bbd/docs/GSAM_QUALIFICATION.md
[admission15]: https://github.com/Chain-Frost/pmp-datapack/pull/15#issuecomment-7380743496
[readback15]: https://github.com/Chain-Frost/pmp-datapack/pull/15#issuecomment-7380664289
[registry]: https://github.com/Chain-Frost/pmp-toolkit/blob/0c388460ecba593a82e8d4e572b4062c52e27bbd/src/pmp_toolkit/data/registry.py#L141-L188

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

## Candidate antecedent rainfall preparation (#29)

The [pre-burst issue](https://github.com/Chain-Frost/hydrology-datapack/issues/29)
tracks the two additional workbooks and their separate source decisions.
This section records the original private preparation. See the [published supplement](#gsam-pre-burst-supplement-131) for current distribution.
[BoM HRS6](https://www.bom.gov.au/water/designRainfalls/document/hrs6.pdf)
§§5.1–5.4 and Appendix B provide comparison clocks. The December 1999
report cannot establish the values, precision or permissions of the
[October 2006 media](https://www.bom.gov.au/water/designRainfalls/pmp/gsam_cd.shtml).

### From verified cells to a candidate JSON series

Use `tools.preparation.gsam_preburst.prepare_series` separately for each
verified worksheet series. Before conversion, bind the workbook SHA-256 to
its source record and obtain the source zone and burst duration from the
worksheet headings. Supply the expected zone and burst duration independently
from the inventory. Retain the original workbook, sheet name, raw numeric
cells, formats and any formula evidence in authorised custody. The function
starts after cell extraction and does not authenticate a workbook.

The [gsam.preburst-v1 schema](../schemas/payloads/gsam.preburst-v1.json) is a
candidate JSON payload for v2. Each `SourceRow` gives hours prior, incremental
and cumulative percentages and the three canonical uppercase A1 cell addresses
on one sheet. Process oldest first. Pass unmodified decimal strings with two
verified printed places, including trailing zeros. Hold other precisions,
hidden digits and unsupported layouts for separate review. Never round a more
precise native cell to force it through this interface.

The candidate intersects HRS6 Tables B.1–B.2 with ordinary GSAM durations.
Entries below give the first interval start relative to the burst in hours.

| Zone | 24 h | 36 h | 48 h | 72 h | 96 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coastal | −33 | −27 | −21 | −15 | −9 |
| Inland | −21 | −18 | −15 | −6 | unavailable |

Each interval spans 10,800 seconds with zero at burst start. Preserve all
dry intervals. Reject mismatched clocks and absent combinations. No empty
or zero-filled substitute is produced. These are structural screens only.
Regional eligibility, transition restrictions and the admissibility of the
burst remain separate Toolkit checks.

Apply a fixed half-unit rounding bound of 0.005 percentage points to each
displayed increment and cumulative value. At each step intersect the running
range with the reported cumulative range. Reject empty intersections or a
decrease in the cumulative column. The independent sum of increments must
be positive and below 100 percent. Preserve both columns without adjustment.
Record `cumulative_residuals(series)` for each interval in hundredths of a
percentage point, positive when the running incremental sum exceeds the
reported cumulative. A numerically compatible display does not qualify the
data. Never normalise to unit mass.

Serialize with `tools.contract.json_bytes`. Reopen with `read_json` and
`validate_payload`, then independently compare every cell and signed time
against the source. Use the [Toolkit HRS6 replay](https://github.com/Chain-Frost/pmp-toolkit/issues/71#issuecomment-7900832034)
for cross-edition comparison only. Keep any differences visible. Admission
still requires item-specific rights and notices, independent verification,
reviewed resource IDs, a sealed v2 profile and installed Toolkit replay.
The existing depth and design-burst resources are unchanged.

### October 2006 workbook adapter and private profile

Use the [original GSAM archive](https://www.bom.gov.au/water/designRainfalls/document/GSAM_CD_Oct_06.7z)
and retain the media, original `readme.txt` and inventory privately.
The two `pre_burst_{zone}.xls` files are under
`GSAM_CD_Oct_06/temporal_distributions/pre_burst_temporal_distributions/`.
Verify each SHA-256 independently before extraction. Review BIFF records for
formulas first. The preparation-only `xlrd` reader can expose cached formula
results and cannot certify that a workbook is formula-free. Bind the reviewed
bytes to the source manifest. Do not generate the expected digest from an
unreviewed input at conversion time.

The 22 December 2026 comparison used the two original BIFF8 workbooks.
Sheet1 columns A, B and C contain integer hours (General), incremental
percent and cumulative percent (both 0.00). No formulas or hidden digits
were observed. Sheets 2 and 3 are empty. Each block begins with an extra
zero reference row three hours earlier than the first HRS6 interval.
Keep this row and its addresses in the transformation evidence. Including
it as an interval would move the historical start three hours too early.
Every subsequent interval, including any zero increment, is retained.

| Burst | Coastal Sheet1 including origin | Inland Sheet1 including origin |
| --- | --- | --- |
| 24 h | A21:C32 | A16:C23 |
| 36 h | A36:C45 | A27:C33 |
| 48 h | A49:C56 | A37:C42 |
| 72 h | A60:C65 | A46:C48 |
| 96 h | A69:C72 | unavailable |

Across these nine blocks, all 55 clocks and both percentage columns agreed
exactly with HRS6 Appendix B. The final displayed increment sums exceed
the stated cumulative by 0.01 percentage point for Coastal 36, 48 and
96 h and Inland 36 and 72 h. The other four close exactly. The 12 h
blocks are outside the supported burst domain. Do not create 120 h data.

Use the `preparation` dependency group. The offline preparation API below
takes the reviewed source record, original bytes and an empty private
resources directory. Repeat for each zone.

```python
from tools.contract import json_bytes
from tools.preparation.gsam_preburst import cumulative_residuals
from tools.preparation.gsam_preburst_profile import extract_workbook

blocks = extract_workbook(workbook, zone=zone, expected_sha256=record["sha256"])
for key, block in blocks.items():
    with (resources / f"{key}.json").open("xb") as output:
        output.write(json_bytes(block.series))
    print(key, block.locator, block.origin, cumulative_residuals(block.series))
```

Stage profile `bom-gsam-preburst` independently of the released profiles.
Use the following fields in the reviewed v2 manifest.

- Each source ID is `gsam.preburst.{zone}`, with the lowercase zone,
  original XLS filename and its own digest and notice.
- Each resource ID appends `.{hours}h`, for example
  `gsam.preburst.coastal.24h`. Use `resources/{id}.json`, schema
  `gsam.preburst-v1`, version `1.0.0`, conversion `lossless-conversion`,
  units `percent of burst`, precision `0.01 percentage points`,
  interpolation `none` and the returned locator including the origin.
- Retain the original copyright and disclaimer, unmodified source link,
  transformation record, zero row, all residuals and independent comparison
  for each series. Bind the [notice index](PROVENANCE.md) and all file
  digests to the reviewed manifest. Do not infer review or rights decisions
  from successful conversion.

After independent review, run the following with the reviewed staging path
and original workbook bytes. Use an unused output directory and a new
immutable pack version for any changed inputs.

```python
from tools.preparation.build_pack import build_pack
from tools.preparation.gsam_preburst_profile import verify_profile

verify_profile(staged, coastal=coastal_bytes, inland=inland_bytes)
archive, index = build_pack(staged, output_directory)
```

The initial `1.3.0-local.1` profile remains an `authorised-local` verification
candidate. Its historical rights decisions and seals remain unchanged.
Keep private staging and evidence outside public Git and CI. The
[separate public supplement](#gsam-pre-burst-supplement-131) below records
the subsequent owner confirmation for both prepared representations.

### Pre-burst admission and installed verification

[PMP8-B](https://github.com/Chain-Frost/pmp-toolkit/issues/71), 22 December 2026.
The reviewed [preparation code](https://github.com/Chain-Frost/hydrology-datapack/pull/30)
at `3e67a28ebd1951af989a49d0be404153d135dd73` was tested with Datapack
main `fad88bba6ba7d7161013be1a0fbc5757d20dbfdf`. See the
[original private preparation record](https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7945105207).

| October 2006 source | Independent check against HRS6 Appendix B | Initial private disposition |
| --- | --- | --- |
| `pre_burst_coastal.xls` | Table B.1, 5 blocks, 35 intervals | Private verification passed. Public supply and commercial use held. |
| `pre_burst_inland.xls` | Table B.2, 4 blocks, 20 intervals | Private verification passed. Public supply and commercial use held. No 96 h series. |

The replay checked the archived media digest, separate workbook identities,
original source links and both notices including the complete readme and
disclaimer. A BIFF record scan found no formulas on any of the six sheets.
All supported start times, increments and cumulative values agreed across
the PDF, workbooks and JSON at integer hours and hundredths of a percentage
point. The five terminal discrepancies above remain in the data. Replaying
the private staging profile with both xlrd 2.0.1 and 2.0.2 reproduced the
sealed archive and detached index byte for byte.

The Linux CPython 3.12.16 check used a clean environment and a local
[Toolkit integration build](https://github.com/Chain-Frost/pmp-toolkit/commit/da9f73f14ace5b1547e69cc007dd6d4a167adba9)
(wheel SHA-256 `5ca002d88b43463b51749b27457bee358b0ce43da9875fd131ab868fa2b8ba6d`).
Offline dependency installation and `pip check` passed. The public
installer, index and configuration matched the
[v1.3.0 inventory](https://github.com/Chain-Frost/hydrology-datapack/blob/fad88bba6ba7d7161013be1a0fbc5757d20dbfdf/.github/releases/v1.3.0.json).
The installed CLI verified all 27 resources of the unchanged `1.2.0`
`complete` profile. The private `1.3.0-local.1` profile was installed into
a separate root, using a separate registry selection.

With socket access disabled, each of the nine AVM combinations ran with
uniform and burst-proportional antecedent rainfall. Synthetic subareas of
40 and 60 km² received burst depths of 450 and 700 mm, giving a 600 mm
catchment mean. Independent checks covered all 220 subarea pre-burst
intervals, the unchanged burst, complete clocks, mean depths and available
rolling and burst-ending windows at 1e-12 mm absolute tolerance. The
Coastal 24 h control reached 693.36 mm over 57 h and passed the export
check under synthetic 36 and 48 h limits of 650 and 680 mm. Both spatial
choices passed. All 16 runs without longer-duration evidence refused
export. These controls establish software behaviour only.

### GSAM pre-burst supplement 1.3.1

On 22 December 2026 the [owner confirmed both uses for both workbooks](https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7949705402).
This supersedes the initial supply and commercial-use holds above.
The decision covers commercial engineering use and onward distribution
of prepared JSON from `pre_burst_coastal.xls` and `pre_burst_inland.xls`.
It excludes the original workbooks and unrelated products. This is an
owner-attested source decision, separate from approval to publish.

The [published v1.3.1 supplement](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1)
ships the standalone v2 profile `1.3.1 / bom-gsam-preburst`. It retains all nine
verified JSON payloads byte for byte. Each notice includes the source link,
workbook identity, original media readme, copyright, disclaimer and permission
reference. The generated notice index links the nine transformation and
verification records. Install the supplement separately from the unmodified
27-resource `1.2.0 / complete` profile distributed in v1.3.0. Applications
must select the two versioned registries separately. The supplement alone
cannot generate a design burst.

#### Reproduce the candidate

In an authorised environment with the preparation dependencies installed,
set `DONOR` to the reviewed private staging folder, `MEDIA` to the original
`GSAM_CD_Oct_06` directory containing `readme.txt`, and `STAGE` and `OUT`
to unused directories outside the repository and source trees.

```sh
python -m tools.preparation.gsam_preburst_supplement "$DONOR" "$MEDIA" "$STAGE"
python -m tools.preparation.build_pack "$STAGE" "$OUT"
```

The first command rechecks workbook cells and private notices, regenerates
the public notices and verifies the resulting manifest before exposing the
new staging directory. The second command builds only the two local assets.
A digest mismatch requires investigation before any further use.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `manifest.json` | 22022 | `d420cd8f44872ca26eb110b5556a15f764b1de83d3db84ac741d6c35f5934415` |
| `hydrology-datapack-1.3.1-bom-gsam-preburst.zip` | 102514 | `6f23ea8c231bf6fce7c3c29797b706b52053837ee3f1bcac7027ba1312e28ece` |
| `hydrology-datapack-1.3.1-bom-gsam-preburst.index.json` | 358 | `2198c6f150a07ee496d4f1a5825b1e8ac8225aca1caea9c02272262a90bf9ab6` |

Use the [installed acceptance procedure](GSAM_PREBURST_ACCEPTANCE.md)
to reproduce the accepted offline replay. See the
[publication receipt](https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7966381196)
for the exact immutable assets. Site-specific engineering adoption remains separate.
