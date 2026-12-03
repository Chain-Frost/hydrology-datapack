# GSAM extension — candidate reference preparation (Toolkit #19)

## Scope and custody

Use the already held BoM October 2006 GSAM media and its original notices,
not another source-acquisition campaign. This branch contains only a candidate
exact-node contract, structural validator and synthetic controls; it does not
contain new BoM payloads or claim source-specific admission.

Reuse the existing published annual EPW and method-zone resources from
v0.1.0-public.3. Match the original source hashes and existing verification
records before reusing them in a later immutable pack version. Existing
rights decisions cover the exact admitted resources only.

| Resource | Action |
| --- | --- |
| `bom.epw.annual` | Retain the verified shared source bytes and native grid; no new conversion |
| Method-zone vectors and rules | Reuse existing native geometry; coordinate any additional GSAM eligibility rules with Toolkit #54 |
| `bom.gsam.epw.autumn` (proposed) | Inspect source identity, units, season; prepare native Float64 GeoTIFF |
| `bom.gsam.taf` (proposed) | Inspect whether the supplied field is already the modified PMP TAF; prepare native Float64 GeoTIFF without applying a second modification |
| `gsam.depth-area.coastal`, `gsam.depth-area.inland` (proposed) | Inspect actual sheets/curves, native source axes, seasonal labels, units, missing values and locators; serialize only source-supported nodes |
| GSAM temporal patterns | Inspect zone, duration, standard area, timing and depth units, normalization convention, source identity and tie rules before defining payloads |

Do not substitute GTSMR winter EPW, DAF, or TAF. Do not infer winter/spring
coverage from historical HRS4 alone. Retain official source bytes, metadata,
source copyright and disclaimer, rights, source URL and transformations.
New source-specific redistribution admission is required for newly prepared
resources; no publication is authorized by this branch.

## Candidate exact-node depth-area schema

The proposed schema is
[`gsam.depth-area-v1`](../schemas/payloads/gsam.depth-area-v1.json).
Each zone carries an explicit policy evidence locator and source nodes with
season, integer duration in seconds, area in km², depth in mm, exact source
locator and nullable missing reason. Preserve available source values and
unavailable cells explicitly. Four historic season names can be retained
without implying all four are supported by the later operational method.
No guessed axes or interpolation, fitted curves, smoothing, clipping or
replacement of missing values. Duplicate season/duration/area keys fail.
The paired Toolkit decoder uses exact lookup only and the existing RegistrySet.

The schema is a proposal for source inspection, not an assertion of the
actual workbook layout or a scientific qualification. Reconcile it with the
held source and Toolkit before freezing an admitted version. Keep extracted
source cells and precision evidence privately where required.

```sh
python -m tools.preparation.gsam_depth_area PRIVATE_TABLE_JSON
python -m pytest tests/test_gsam_depth_area.py
```

Use the existing pack builder, resource manifest, provenance and release
verification process only after source verification. No separate installer
or runtime original-file reader. No changes to published assets.

## New native grids only

Apply the owner-approved EPSG:4283 metadata assignment to the original
GSAM grids. Record the original CRS evidence, any difference from the
working assumption and the source hash; retain exact grid geometry, values,
NoData and orientation. See Toolkit
[owner decision](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242712454)
and [existing receipt](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7239559768).

Use the existing `tools.preparation.ascii_grid` converter with the exact source
SHA-256, original CRS evidence plus owner assignment decision, and rights
evidence. Verify all new values and masks independently with
`tools.verification.verify_grid` when its strict source CRS check is met;
if a sidecar differs, preserve it and apply the previously accepted
assignment-only verification procedure, not a warp or a false source label.
Do not repeat the annual raster campaign. Preserve the Test A/B annual
EPW residuals in scientific acceptance, rather than tuning extraction.

## Acceptance

- Confirm exact source members, guide edition and original metadata.
- Independently compare serialized values and axes against the source;
  report missing rows and precision, then qualify interpolation separately.
- Verify new grids bitwise and independently reproduce Test A/B factors.
- Confirm all prepared patterns close in their original interval convention.
- Build private immutable profiles with actual digests and notices; use
  selected profiles from a single version. Verify offline installation and
  Toolkit replay; no raw files at runtime.
- Seek separate rights admission and independent scientific review before
  publishing or expanding the public applicability contract.
