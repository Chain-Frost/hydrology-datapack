# Reference preparation — work package D

This is development-only tooling, stacked on the Datapack foundation PR #1.
No real source bytes, extracted numeric series or prepared assets are included.
The local worksheet and archive audit is already complete; reuse the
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
| GSAM/GTSMR annual EPW | Identified held members byte-identical; WGS84 companion verified in local receipt; full binary64 conversion and independent checks | Pending both source lineage and rights |
| Winter EPW, DAF, TAF | Independently bind actual source member, companion projection and precision | Pending; no transfer of annual-grid rights |
| GSAM/GTSMR native GIS zones | Local audit identifies GSAM October 2006 native method zones, GDA94; preserve overlap and raw attributes | Owner directs prepared-vector redistribution; item-specific rights and notices remain unresolved |
| GSDM duration limits | Local audit identifies official GSAM October 2006 duration lines, GDA94; no Figure 2 reconstruction needed | Same bounded owner direction; source-specific admission and applicability review pending |
| GTSMR/GSAM numeric and pattern files | Bind actual workbook/sheet/range, units, standard area and storm IDs | Pending item-specific rights |
| Sorell worked example | Third-party source; private fixtures and discrepancy retained | No public extracted fixture grant established |
| ARR climate resources | [ARR copyright](https://arr.ga.gov.au/copyright) and [guideline notice](https://www.arr-software.org/arr-web/) provide a CC BY 4.0 candidate for unexcluded GA/ARR material; inspect the actual version/table, attribution and third-party exclusions | Separate item-specific admission; no extension to BoM |

Use the acquisition/permissions enquiries already drafted in Toolkit PR #31
section 9.4. Ask explicitly about local preparation, public prepared JSON/GIS/TIFF
redistribution, commercial use, attribution and any co-owner permissions. No
enquiry sent or permission assumed. Preserve actual acquisition terms and
publisher replies privately; record reviewed public dispositions under Toolkit #3.

## First conversion: annual EPW (#27)

Run from a checkout of this branch in a Python environment with rasterio and
its NumPy dependency installed (not required for normal Datapack contract tests).
Install the normal dev group for tests. All source/output/receipt paths must be
in authorised private storage outside the public checkout. Do not use CI
artifacts for real sources or results.

```text
python -m tools.preparation.ascii_grid SOURCE.asc NEW_PRIVATE_DIRECTORY \
  --source-sha256 EXPECTED_SOURCE_HASH --crs EPSG:4326 \
  --crs-evidence PRIVATE_COMPANION_PROJECTION_RECORD \
  --rights-evidence PRIVATE_PERMISSION_RECORD --tile-size 256
```

The EPSG value above is an example appropriate only to the verified WGS84 annual
source, not a default. The supported input is six-field ESRI ASCII Grid with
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

Independent reviewer: parse the original with a separate implementation (e.g.
GDAL AAIGRID explicitly configured Float64, with documented precision behavior);
verify every parsed value and validity cell, independently reconstruct native
centres and extents, compare representative random windows, both GSAM polygon
centre sets and means, and explain/bound the published mean residuals without
tuning. Benchmark 128/256/512/1024 tiles where appropriate: bytes, elapsed
conversion, peak RAM, cold/warm window reads on Windows/Linux. Retain raw timings
privately. Existing float32 derivative is comparison-only. Repeat independently
for winter EPW, DAF and TAF; do not assume shared headers or CRS. Test zero-centre,
edge, partial-coverage and NoData refusal at the Toolkit provider boundary.

## Native vectors (#25)

The separate [Datapack PR #2](https://github.com/Chain-Frost/pmp-datapack/pull/2)
implements the optional QGIS viewer and documents the proposed canonical
GeoPackage. The [local audit disposition](https://github.com/Chain-Frost/pmp-toolkit/issues/25#issuecomment-7239060355)
identifies the GSAM October 2006 native method-zone and GSDM duration-limit layers,
both GDA94 (EPSG:4283). Retain the original blank label, transition overlaps and
multipart duration linework. Do not duplicate this GIS utility or reconstruct
these maps. The owner directs prepared GIS vector redistribution; that is not
an item-specific rightsholder grant. Keep the existing admission gate.

First establish exact archive member identity and projection, field encodings,
feature counts, geometries, overlaps and source terms. Use GDAL ogr2ogr locally
to copy to a new GeoPackage with explicitly selected layer, **without** -t_srs,
-simplify, -makevalid or inferred CRS. Do not split overlapping polygons or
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
