# Reference preparation — work package D

This is development-only tooling on the merged Datapack foundation. Store all
real reference inputs, prepared outputs and detailed evidence in authorised
private storage. Reuse the completed local worksheet and archive
[receipt](https://github.com/Chain-Frost/pmp-toolkit/issues/22#issuecomment-7238808916).

## Rights disposition (28 November 2026)

The [BoM copyright notice](https://www.bom.gov.au/copyright) distinguishes specific
licences from default personal/internal use. Its default terms do not permit
third-party supply or commercial use; additional use requires permission.
The [data catalogue](https://www.bom.gov.au/metadata/catalogue/license.shtml)
also distinguishes access from licensed use. Public download, a source hash,
a format change and the software licence are not redistribution grants.
No BoM asset is admitted by this PR. Private conversion must itself be authorised;
a permission-reference argument is not a legal determination.

| Candidate | Preparation / identity gate | Public status |
| --- | --- | --- |
| GSDM June 2003 manual, Fig 4/7, Tables 1/2, Fig 6 | Exact edition/locator, original numerical series preferred, extracted representation separately reviewed | Pending item-specific terms and derivative grant |
| GSAM Oct 2006 worksheet | Blank template; no embedded DDA data. Use independently authored reporting code | Original/derivative copying not admitted |
| GSAM October 2006 annual EPW | Local internal preparation under the GSAM notice and BoM default terms. Source bytes match the held GTSMR grid. The original datum is not established; the owner adopts EPSG:4283 by assignment only. | Item-specific onward terms and admission pending |
| GTSMR September 2005 winter EPW, DAF, TAF | Verify each named grid against its own member. Use the owner-adopted EPSG:4283 assignment, not an inferred original datum. BoM describes their use in the GTSMR procedure. The local non-commercial review relies on that intended use and the default internal-use terms. The package records a separate, non-transferable sponsor licence. | Item-specific onward terms and admission pending |
| GSAM autumn EPW and GSAM TAF | Apply the owner-adopted EPSG:4283 assumption during preparation; numerical qualification remains outstanding. | Onward terms and numerical qualification pending |
| GSAM October 2006 method and transition vectors | Canonical conversion with adopted GDA94 assignment and QGIS 4+ viewing are tracked in Datapack PR #2. | Owner clearance recorded in Toolkit #3. Profile admission and release approval pending. |
| GSAM October 2006 GSDM duration limits | Canonical Figure 2 coordinate/attribute parity and adopted GDA94 assignment recorded in Datapack PR #2. | Same bounded clearance. Include the GSAM attribution, copyright notice and full disclaimer. |
| GTSMR/GSAM numeric and pattern files | Bind actual workbook/sheet/range, units, standard area and storm IDs | Pending item-specific rights |
| Sorell worked example | Third-party source; private fixtures and discrepancy retained | No public extracted fixture grant established |
| ARR climate resources | [ARR copyright](https://arr.ga.gov.au/copyright) and [guideline notice](https://www.arr-software.org/arr-web/) provide a CC BY 4.0 candidate for unexcluded GA/ARR material; inspect the actual version/table, attribution and third-party exclusions | Separate item-specific admission; no extension to BoM |

Keep acquisition terms and any publisher correspondence privately. Record
reviewed dispositions under [Toolkit #3](https://github.com/Chain-Frost/pmp-toolkit/issues/3).
The [vector clearance](https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7239401245)
and the [raster packaging direction](https://github.com/Chain-Frost/pmp-toolkit/issues/3#issuecomment-7239378332)
are separate decisions. Prepared raster release profiles carry the applicable
notice and attribution in the same folder as the TIFF resources.

## First conversion: annual EPW (#27)

Run from a checkout of this branch with `python -m pip install --group preparation`.
Add `--group dev` for repository checks. The hosted test matrix uses the preparation
group to exercise the synthetic GDAL checks on Python 3.11 and 3.14.
All source/output/receipt paths must be
in authorised private storage outside the public checkout. Do not use CI
artifacts for real sources or results.

```text
python -m tools.preparation.ascii_grid SOURCE.asc NEW_PRIVATE_DIRECTORY \
  --source-sha256 EXPECTED_SOURCE_HASH --crs EPSG:4283 \
  --crs-evidence OWNER_ADOPTED_CRS_DECISION \
  --rights-evidence PRIVATE_PERMISSION_RECORD --tile-size 256
```

The EPSG value above is the owner-adopted GDA94 assignment, not a verified
historical source datum or automatic converter default. See the
[owner decision](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242712454). The supported input is six-field ESRI ASCII Grid with
explicit finite NoData, positive square-cell spacing and paired lower-left
corner or centre coordinates. The converter parses values directly to binary64
rather than using a potentially Float32-default ASCII driver. It writes
north-first native cells with no warp, resample, fill or downcast; tiled DEFLATE
and floating-point predictor are lossless. Output is a new scratch directory
with a TIFF and a private receipt including source/output SHA-256, geometry,
counts, dependencies and evidence references. It refuses an existing directory,
malformed rows, missing provenance arguments and mismatched source hashes.
It compares all decoded values bitwise and actual mask bytes against its parser,
checks metadata, and removes incomplete output on caught failures. This is a
self-check, not independent verification. No automatic manifest admission.

Run the independent GDAL AAIGrid Float64 parser using the explicitly declared
trial CRS for numerical/registration verification:

```text
python -m tools.verification.verify_grid SOURCE.asc PRIVATE_OUTPUT/grid.tif --crs EPSG:4283
```

The verifier compares every binary64 value and mask byte, checks native
numeric registration and the declared TIFF CRS tag, requires a self-contained TIFF and records
the input and output hashes. Save its JSON output in private storage. The
independent reviewer also reconstructs native centres and extents, checks random
windows and both GSAM polygon centre sets, and records the published mean
residuals with the geometry, rounding and weighting tests used to assess them.
Repeat these checks for winter EPW, DAF and TAF using their own evidence.

For storage and read benchmarks, convert each tile size separately with fixed
GDAL cache settings, sample peak process working set, and record conversion
time including verification and hashing. Compare the tiled DEFLATE output with
an uncompressed tiled GeoTIFF at the same tile size and confirm decoded parity.
Read the same seeded windows and masks on all variants, recording separate
fresh-handle and repeated same-handle timings. Specify the OS cache conditions
and platform. Keep raw timings privately. Test zero-centre, edge,
partial-coverage and NoData refusal at the Toolkit provider boundary.

The Windows annual EPW comparison used 128 seeded 64-by-64 windows, a
128 MiB GDAL cache and an unflushed OS cache. The 128-pixel DEFLATE build
was about 6.7% larger than 256 pixels and completed a fresh-handle batch
in 0.175 s versus 0.462 s. Larger tiles took longer. An uncompressed
256-pixel copy was about 8.5 times larger than the 128-pixel DEFLATE file.
Keep the 128-pixel build as the private annual candidate for this access
pattern. The other grid candidates retain their measured conversion
settings until their own access patterns are reviewed.

## Adopted CRS — assign only

The owner has selected EPSG:4283 (GDA94 geographic) for the original PMP
shapefiles and ASCII grids. Source-specific datum evidence is inconclusive;
this is a documented working assumption, not publisher confirmation. No
coordinate transformation, warp, reprojection or resampling is authorized.

The four existing Float64 TIFFs have verified numeric values, mask and
registration but were tagged EPSG:4326. Keep the earlier files and receipts
unchanged. On new copies only, use GDAL metadata assignment (for example,
`gdal_edit.py -a_srs EPSG:4283 COPY.tif` with GDAL PAM disabled), then verify
the embedded CRS, identical affine transform, dimensions, Float64 values
and masks against the earlier TIFFs/source. No re-encoding or repeat
benchmark is required. Generate new output and profile hashes, preserve
the source identities and record the assumption in the new manifest and
verification records. Replay the affected installed spatial controls.
Existing EPSG:4283 GeoPackages need no coordinate changes. Prepare the
remaining seasonal GSAM grids under the same assumption without claiming
their numerical qualification. Existing rights, scientific residual and
release review gates remain; datum research does not block development.

## Native vectors (#25)

The separate [Datapack PR #2](https://github.com/Chain-Frost/pmp-datapack/pull/2)
implements the optional QGIS viewer and documents the proposed canonical
GeoPackage. The [local audit disposition](https://github.com/Chain-Frost/pmp-toolkit/issues/25#issuecomment-7239060355)
identifies the GSAM October 2006 native method-zone and GSDM duration-limit layers,
both carrying the adopted GDA94 (EPSG:4283) assignment. Retain the original blank label, transition overlaps and
multipart duration linework. Do not duplicate this GIS utility or reconstruct
these maps. The owner has recorded clearance for the two prepared layers.
The official versioned profile and release approval are separate steps.

First establish exact archive member identity and record the owner-adopted CRS, field encodings,
feature counts, geometries, overlaps and source terms. Use GDAL ogr2ogr locally
to copy to a new GeoPackage with explicitly selected layer, **without** -t_srs,
-simplify, -makevalid. Assign EPSG:4283 only where a CRS is missing or the existing assignment is to be corrected; do not transform coordinates. Do not split overlapping polygons or
turn duration limit lines into zones by guessing topology. Record command,
version, source component hashes and GeoPackage SHA-256. Independent Fiona/GDAL
and Shapely comparison must check all features, field values (including nulls,
Unicode and field types), CRS, geometry coordinates, multipart topology and
layer mapping. Any driver normalization must be documented and approved.
GSAM/GTSMR transition display erratum is not a geometry correction. Only
reconstruct genuinely missing authoritative layers. Preserve local metric
Figure 6 storm templates separately. Coordinate boundary semantics with #7.

## Numerical resources (#24)

Do not repeat the blank worksheet search or the private 21-duration/49-spatial
row reconstruction. Use the actual local Figure 4 candidate and bind it to its
own hash (not the earlier different workbook digest). Prefer independently
verified source samples, not an undocumented polynomial. Retain raw table
categories/units and point-depth entries separately, validate source axes,
withheld anchors, point-to-1-km² join, cross-duration consistency and domain
edges, and record interpolation uncertainty. Preserve the Sorell 45-minute
discrepancy. Prepare GTSMR/GSAM original numeric/temporal tables and Fig 7,
Tables 1/2 separately. Do not freeze a competing numeric resource schema:
coordinate canonical IDs and payload fields with Toolkit #4/#6 and method
owners before serialising real resources. No public series without admission.

## Integration

A local conversion receipt is not a v1 source notice or reviewed manifest.
After separate rights and independent scientific reviews, construct the
existing v1 manifest with actual resource hash, source IDs, locator, units,
precision, coverage, conversion metadata and rights/verification records.
Use the existing pack builder, with the agreed profile and Toolkit version.
No source-format runtime fallback, public data release, tag or publishing
workflow is authorised by this branch.
