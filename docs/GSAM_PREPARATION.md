# GSAM source preparation (Toolkit #19)

The candidate uses the owner-held October 2006 BoM GSAM media, version 1.
Keep the original media, readme, copyright and disclaimer, workbooks, maps,
worksheet images and official example geometries in local custody.
The local reference profiles carry the source notice and file-level
provenance. Separate onward distribution or commercial use of the new
resources requires a source-specific disposition. The guidebook cover photo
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
