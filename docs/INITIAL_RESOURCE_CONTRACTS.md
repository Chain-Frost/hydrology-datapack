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
Rasters retain native EPSG:4326, vectors retain EPSG:4283; no reprojection,
resampling or silent fallbacks in prepared assets. The proposed native grid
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
short-duration series and seven longer-duration smooth/rough pairs. The
actual duration nodes and source identity must be independently verified
against the held source at serialization; the invented test values are not
a scientific duration/terrain reference.

The two unresolved rough-terrain 1000 km² endpoints must not silently become
numeric data. In this proposal an unqualified edge sample has JSON null and
a nonempty reason. No interior missing sample, nonfinite number, duplicate
curve key, nonincreasing area axis or unsupported terrain grouping is
accepted. At least two available areal samples per curve are required.
The decoder must refuse evaluation at, beyond, or in a bracket touching an
unavailable endpoint unless a separately reviewed source policy is adopted.
No extrapolation or smoothing. This proposal does not qualify the
log-area or intermediate-duration interpolation, point join or rounding
policy; #8 and #20 own those decisions. Keep Table 2 printed anchors
separate rather than overriding Figure 4 values with them.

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

## Subsequent numerical payloads

Proposed IDs for owner discussion only, without a frozen schema:
`gsdm.temporal` (Table 1); `gsdm.ellipse-depths` (Table 2);
`gsdm.monthly-factors` (Figure 7).
Keep units, printed categories, cumulative/incremental semantics and
independently reviewed source precision explicit. Figure 6 local metric
geometry is a distinct spatial resource. GTSMR and GSAM depth-area, pre-burst
and temporal resources require method-specific duration, region/season,
standard-area, storm identifier and missing-value contracts; agree with
#10/#11/#12 before serializing the 81 staged workbooks. Preserve the published
coastal-summer depth-area exception, not a monotonicized version. Do not
repeat source extraction or define a generic workbook-cell runtime interface.

## Compatibility and private installation

The current Toolkit 0.0.0.dev0 distribution is **synthetic only**, by the
accepted v1 envelope. Proposed next compatibility candidate:
`0.1.0.dev1` (or coordinator-approved equivalent), built from a reviewed
provider/decoder commit and pinned by exact version, commit and wheel SHA-256.
Do not bump a concurrent Toolkit branch or weaken the version gate from this
PR. Use an independently reviewed detached-index SHA-256, explicit root and
single version selection. Start with the verified rasters/vector profile
before the first method-specific numerical payload; use `authorised-local`
distribution and source-specific rights/verification entries where permitted.
Do not relabel real data synthetic or populate fictitious review records.
Test the exact installed wheel, without source files/network, on the existing
private controls and refusal cases. Retain source identity, data hashes and
notices. Public distribution requires separate #3 decisions and owner approval.

## Review requested

Toolkit #6: accept or revise the catalogue IDs, format contracts and reviewed
non-synthetic compatibility version; implement the decoder with #8.
Toolkit #8: confirm source duration nodes, exact point/curve handling, edge
refusal and interpolation policy before freezing the numerical payload.
Toolkit #20: independent source and installed-engine acceptance; review the
remaining GSAM and Sorell discrepancies rather than adjusting source values.
Toolkit #24/#27: serialize the existing private staging only after the
relevant interface and rights reviews. No duplicate source acquisition.
