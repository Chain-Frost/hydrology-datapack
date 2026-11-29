# Initial prepared resource contracts — proposal for WP D, C and method owners

No real source values, private evidence or data assets are committed here.
This is a review proposal, not a scientific, rights, or compatibility admission.
It does not modify the merged v1 distribution envelope or the runtime registry.

## First profile selection

[Proposed ID and path catalogue](../schemas/resource-catalogue-proposal.json).
Use one immutable version across explicitly selected profiles; the same file
may back two distinct GeoPackage-layer resources in the `vectors` profile.
Use `spatial` for the four independently verified TIFFs, unchanged from the
[private conversion receipt](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7239559768).
The shared annual EPW ID is method-independent because the held GSAM and
GTSMR native annual bytes match. Winter EPW, DAF and TAF remain GTSMR-specific
IDs. Do not use them as substitutes for the unresolved GSAM autumn EPW or GSAM
TAF candidates. The GSDM engine applies its moisture divisor, not the provider.
The owner adopts **EPSG:4283 (GDA94 geographic)** for all original PMP
shapefiles and ASCII adjustment grids as an explicit working assumption,
not a verified publisher datum. Assign metadata only, with unchanged
numeric coordinates, geotransform, raster values and masks. Existing
EPSG:4283 vector files need no conversion. The four earlier EPSG:4326
TIFFs retain their numerical verification but require metadata assignment
on new copies and new versioned manifest, resource and index hashes.
Prior installed-profile replay is conditional on its earlier label.
Preserve the earlier evidence and repeat only affected spatial replay.
No datum transformation, raster warp or resampling of source data.
See the [owner decision](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242712454). The proposed native grid
schema requires a verified single-band north-up Float64 TIFF, original
registration and actual mask. Use the v1 manifest for source/rights/CRS/units,
notice links, versions, exact file hashes and verification records. No
additional fields are added to the envelope. The catalogue itself is not an
installable manifest; actual review records and real files are required.

Vector schema IDs preserve the source fields `PMP_ZONE`, `Area` and
`GSDM_Limit`, raw labels and geometry, including overlaps and multipart lines.
They do not encode a method's boundary-side or precedence rules. Validate
the actual source field types against PR #2 before freezing these IDs.
The optional QGIS companion references these exact paths and pinned profiles.

## First numerical resource: GSDM DDA

The owner has deferred automatic terrain extraction (#9). Prioritise the manual
terrain/elevation-input engine (#8). It can use a caller-supplied synthetic
resource before any real-data pin is accepted.

Proposed resource `gsdm.dda`, schema `gsdm.dda-v1`, profile `gsdm`.
[JSON Schema](../schemas/payloads/gsdm.dda-v1.json) and
[structural validator](../tools/preparation/gsdm_dda.py) are reviewable
development artifacts. Toolkit owns the corresponding typed runtime decoder;
use its existing `Registry.json_lookup(id, schema, validate)` entry point.
Do not create a second runtime registry or import the Datapack tooling at runtime.

Represent the independently reviewed Figure 4 source samples, not fitted
polynomial coefficients. Each curve carries integer minutes, terrain category
and separate printed point depth in mm. Samples have dimensionless
log10(area in km²) coordinates and depths in mm. Preserve the actual
reviewed 0–3 axis and sample precision; do not regenerate from a polynomial
or infer a missing source value. The proposed schema requires four combined
short-duration series and seven longer-duration smooth/rough pairs. The method
owner confirmed the exact Figure 4 duration nodes in minutes:
15, 30, 45, 60 (combined), 90, 120, 150, 180, 240, 300 and 360 (smooth
and rough). Require the exact keys and non-collapsing ordinary-area axis
in binary64, matching the Toolkit decoder in PR #37. Bind the held source
identity at serialization; test depths are invented.

The two unresolved rough-terrain 1000 km² endpoints must not silently become
numeric data. In this proposal an unqualified edge sample has JSON null and
a nonempty reason. No interior missing sample, nonfinite number, duplicate
curve key, nonincreasing area axis or unsupported terrain grouping is
accepted. At least two available areal samples per curve are required.
The decoder must refuse evaluation at, beyond, or in a bracket touching an
unavailable endpoint unless a separately reviewed source policy is adopted.
No extrapolation or smoothing. The method owner has selected linear
depth/ordinary-area point join for
0–1 km², linear depth against log10-area above 1 km², then per-component
log-depth versus linear-duration interpolation. The 1 h lower node is
combined; exact available nodes remain valid and zero-weight terrain
need not be queried. This is interim implementation agreement, not
independent scientific acceptance; #20 retains that gate and review of
rounding. Keep Table 2 printed anchors separate rather than overriding Figure 4 values with them.

Validate authorised local serialization, using the actual source hashes and
independent review record (not the earlier different workbook hash):

```sh
python -m tools.preparation.gsdm_dda PRIVATE_DDA_JSON
python -m pytest tests/test_gsdm_dda.py
```

A passing structural check is not evidence of source-value equivalence or
permission. Compare every serialized available value and axis to the private
source-bound staging, record the two unavailable edges, and replay existing
BoM/Sorell fixtures only after the engine and source policy are accepted.
Retain the Sorell 45-minute discrepancy and do not tune the source.

## GTSMR depth-area payload

[Toolkit PR #36](https://github.com/Chain-Frost/pmp-toolkit/pull/36) proposes
three `gtsmr.depth-area.*` resources in profile `gtsmr` sharing
`gtsmr.depth-area-v1`. This PR now matches its decoder and documents
source-specific names in the catalogue. The September 2005 CD uses
`coastal_summer.xls` and `inland_summer.xls` for the tables mapped to
the `coastal-annual` and `inland-annual` resource IDs. Retain the CD
member names in source records. The prepared JSON carries
`table_kind`, `interpolation`, `policy_evidence` and ordered curves
with integer seconds, ordinary area (km²), depth (mm), and explicit
nullable missing reason. Coastal annual uses six durations (24, 36,
48, 72, 96, 120 h); inland annual and SW WA winter use the first five.
Each curve retains at least two ordered area nodes in 1–150,000 km² and
at least one available sample. Preserve original values, null gaps and
published nonmonotonic segments; do not sort, smooth, fill or extrapolate
silently. Source-cell identity and verification belong in the associated
private evidence. Exact-only remains a supported historical policy. Following the
[working interpolation decision](https://github.com/Chain-Frost/pmp-toolkit/issues/20#issuecomment-7253075667),
prepare new log-area candidates for development and diagnostic replay.
The original XLS nodes are unchanged; the 4,560 companion-curve comparisons
favor log-area (maximum residual 0.715 mm versus 7.720 mm for linear area).
This preparation does not establish engineering acceptance or redistribution
rights. Retain the original source identity and exact-only payload, and
reissue changed payload/manifest/archive identities under a new immutable
pack version. Independent #20 engineering qualification remains separate;
ordinary candidate tests and diagnostic replays need not wait for it.

[JSON Schema](../schemas/payloads/gtsmr.depth-area-v1.json) ·
[Preparation validator](../tools/preparation/gtsmr_depth_area.py).

```sh
python -m tools.preparation.gtsmr_depth_area PRIVATE_TABLE_JSON
python -m pytest tests/test_gtsmr_depth_area.py
```

To prepare a new candidate from each retained source-bound exact-only JSON:

```sh
python -m tools.preparation.gtsmr_depth_area PRIVATE_TABLE_JSON \
  --log-area-output NEW_PRIVATE_TABLE_JSON \
  --source-sha256 ORIGINAL_PAYLOAD_SHA256 \
  --policy-evidence https://github.com/Chain-Frost/pmp-toolkit/issues/20#issuecomment-7253075667
```

The command verifies the source digest, preserves all curve samples, validates
both payloads and prints old/new SHA-256 identities. It refuses existing output
paths, including the input. It does not modify manifests or install data. The
local custodian must update the new version's metadata, source notices and
trusted pins and verify the combined profiles with the current compatible
Toolkit build. Record actual wheel/commit/hash per replay as evidence, not as
a permanent wheel-specific compatibility restriction. Retain missing brackets,
source increases and domain refusal. No re-extraction is required.

## Subsequent numerical payloads

Proposed IDs for owner discussion only, without a frozen schema:
`gsdm.temporal` (Table 1); `gsdm.ellipse-depths` (Table 2);
`gsdm.monthly-factors` (Figure 7).
Keep units, printed categories, cumulative/incremental semantics and
independently reviewed source precision explicit. Figure 6 local metric
geometry is a distinct spatial resource. Remaining GTSMR and GSAM pre-burst,
GSAM depth-area and temporal resources
require method-specific duration, region/season, standard-area, storm
identifier and missing-value contracts; agree with #10/#11/#12 before
serializing the remaining staged workbooks. Preserve the published
coastal-summer depth-area exception, not a monotonicized version. Do not
repeat source extraction or define a generic workbook-cell runtime interface.

## Compatibility and private installation

The current Toolkit 0.0.0.dev0 distribution is **synthetic only**, by the
accepted v1 envelope. Proposed next compatibility candidate:
`0.1.0.dev1` (or coordinator-approved equivalent), built from a reviewed
provider/decoder commit and pinned by exact version, commit and wheel SHA-256.
Do not bump a concurrent Toolkit branch or weaken the version gate from this
PR. Use an independently reviewed detached-index SHA-256, explicit root and
single version selection. Start with the adopted GDA94-assumption raster and vector profiles
before the first method-specific numerical payload; use `authorised-local`
distribution and source-specific rights/verification entries where permitted.
Do not relabel real data synthetic or populate fictitious review records.
Test the exact installed wheel, without source files/network, on the existing
private controls and refusal cases. Retain source identity, data hashes and
notices. Public distribution requires separate #3 decisions and owner approval.

## Local profile preflight

Once reviewers have agreed the resource catalogue, completed actual source
records, payload/format checks and rights dispositions, and pinned the
compatible Toolkit version, construct a staging directory with the existing
v1 manifest and its reviewed file digests, notices and verification records.
Run the new preflight before the existing deterministic builder:

```sh
python -m tools.preparation.check_profile PRIVATE_STAGED_PROFILE
python -m tools.preparation.build_pack PRIVATE_STAGED_PROFILE NEW_PRIVATE_OUTPUT
```

The preflight checks exact proposed profile membership and declared resource
metadata, every manifest file's pinned byte identity, both numerical payload
validators, and matching GTSMR table kind. It never replaces expected hashes,
makes rights decisions, reads original source files, builds or installs a
pack. This is a check of an owner-controlled staging snapshot: keep the
staging bytes unchanged between review, preflight and build. Raster/vector
format and scientific verification remain separate; matching hashes alone
cannot prove those decisions. The adopted CRS is an explicit engineering assumption;
passing preflight is not evidence of the historical source datum or public admission. The existing builder checks file identity again.
Use a reviewed external index pin for installed replay. If a proposal changes,
revise the catalogue by review rather than bypassing preflight.

## Review requested

Toolkit #6: accept or revise the catalogue IDs, format contracts and reviewed
non-synthetic compatibility version; implement the decoder with #8.
Toolkit #8: interim duration, edge and interpolation policies received;
preparation validator aligned with PR #37. Toolkit #10: review the matching
GTSMR contracts and interim exact-only policy against PR #36. Retain #20
qualification.
Toolkit #20: independent source and installed-engine acceptance; review the
remaining GSAM and Sorell discrepancies rather than adjusting source values.
Toolkit #24/#27: serialize the existing private staging only after the
relevant interface and rights reviews. No duplicate source acquisition.
