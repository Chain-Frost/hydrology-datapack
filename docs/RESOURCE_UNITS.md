# Canonical resource units

Use the resource ID, resource version and payload schema to interpret values.
The manifest `units` string is a resource-level summary. Axes, source
attributes and secondary quantities can carry different units within the
same resource. Bind any comparison to the original source IDs and locator,
the prepared file digest and the resource verification record. See the
[distribution contract](CONTRACT.md).

## Manifest checks

[Manifest parsing](../tools/contract.py) rejects missing or blank units on every
resource. For the depth, template, PMP temporal, pre-burst and climate
schemas below it also checks the declared scale. Native grid checks use the
resource ID because the same schema carries both depths and factors.
For `pmp.temporal-v1` the two published labels and the synthetic label
`dimensionless` are equivalent. The original label is retained.
The checks perform no conversion. Any change of scale during preparation
requires an explicit source unit, target unit, transformation record and
verification. A correction to a sealed pack requires a new version.

Mixed vector attributes, applicability rules, ARR Parquet columns and
unrecognised schemas retain their own field contracts. A valid label alone
cannot establish that the stored numbers use that scale. Check the payload
and source evidence separately.

## Published complete profile

The table covers all 27 entries in the [1.2.0 complete profile](CONSOLIDATED_RELEASE.md).
Manifest schema generation 2, SHA-256
`53acfa976a87447a603f170580648f37b17e5665279fcd258a5734a2ae8e6363`.
The final column describes field-level representation from the payload
contracts and recorded preparation. Use the exact manifest entry for the
full workbook, member, notice and verification locators.

| Resource ID | Payload schema | Manifest units | Source and prepared representation |
| --- | --- | --- | --- |
| `bom.ifd.wa.2016.depths` | `bom.ifd.wa.2016.netcdf-v1` | mm | BoM 2016 WA IFD mosaic. NetCDF stores packed design depths with event-group scales of 1, 0.1, 0.01 or 0.001 mm. Decode once and use acquisition status for coverage. Geographic grid spacing is 0.025 degrees in EPSG:4283. Retain all 522 probability–duration band identities. |
| `arr.climate.global-warming` | `arr.climate.global-warming-v1` | degC | ARR Book 1 v4.2 Table 1.6.2. Lower, central and upper temperature changes in °C for each SSP and horizon, relative to 1961–1990. |
| `arr.climate.rainfall-rates` | `arr.climate.rainfall-rates-v1` | %/degC | ARR Book 1 v4.2 Tables 1.6.1 and 1.6.5, with Wasko et al. (2024) evidence. Lower, central and upper rainfall change coefficients in percent per °C indexed by integer-second duration classes. |
| `gsdm.monthly-moisture` | `gsdm.monthly-moisture-v1` | % | BoM GSDM Figure 7. April–November calendar month and moisture percentage. An adjustment uses the percentage divided by 100. |
| `gsdm.dda` | `gsdm.dda-v1` | mm | BoM GSDM Figure 4. Integer minutes, separate point depths in mm and sampled areal depths in mm on the dimensionless log10(area / 1 km²) axis. Unqualified endpoints remain null. |
| `gsdm.temporal` | `pmp.temporal-v1` | dimensionless fractions | BoM GSDM Table 1. Duration-normalised time and cumulative burst fractions, both on 0–1 axes. |
| `gsdm.table2` | `gsdm.table2-v1` | mm | BoM GSDM Table 2. Integer minutes and printed smooth and rough depths in mm by ellipse category. Retain these separately from Figure 4 point and areal depths. |
| `gsdm.spatial-template` | `gsdm.spatial-template-v2` | m | BoM GSDM Figure 6 and Table 2 areas. Local template coordinates in metres, nominal areas in km² and categorical ellipse identifiers. Apply the explicit placement procedure before geographic use. |
| `gtsmr.depth-area.coastal-annual` | `gtsmr.depth-area-v1` | mm | GTSMR September 2005 CD `coastal_summer.xls`. Integer durations in s, ordinary areas in km², depths in mm. Preserve unavailable samples and source increases. |
| `gtsmr.depth-area.inland-annual` | `gtsmr.depth-area-v1` | mm | GTSMR September 2005 CD `inland_summer.xls`. Integer durations in s, ordinary areas in km², depths in mm. Preserve unavailable samples and source increases. |
| `gtsmr.depth-area.swwa-winter` | `gtsmr.depth-area-v1` | mm | GTSMR September 2005 CD `swwa_winter.xls`. Integer durations in s, ordinary areas in km², depths in mm. Preserve unavailable samples and source increases. |
| `gtsmr.temporal.coastal` | `pmp.temporal-v1` | dimensionless fractions | GTSMR coastal temporal workbooks. Standard areas in km² and applicable pattern/source durations in integer s. Normalised time and cumulative burst fractions use 0–1 axes. |
| `gtsmr.temporal.inland` | `pmp.temporal-v1` | dimensionless fractions | GTSMR inland temporal workbooks. Standard areas in km² and applicable pattern/source durations in integer s. Normalised time and cumulative burst fractions use 0–1 axes. |
| `gtsmr.temporal.swwa` | `pmp.temporal-v1` | dimensionless fractions | GTSMR swwa temporal workbooks. Standard areas in km² and applicable pattern/source durations in integer s. Normalised time and cumulative burst fractions use 0–1 axes. |
| `bom.epw.annual` | `bom.native-grid-v1` | mm | Native annual ASCII EPW from the GSAM CD, with shared GTSMR annual source identity. GeoTIFF cell values are EPW depths in mm. |
| `bom.gtsmr.epw.winter` | `bom.native-grid-v1` | mm | Native GTSMR winter ASCII EPW. GeoTIFF cell values are EPW depths in mm. |
| `bom.gtsmr.daf` | `bom.native-grid-v1` | dimensionless | Native GTSMR ASCII DAF. GeoTIFF cell values are dimensionless adjustment factors. |
| `bom.gtsmr.taf` | `bom.native-grid-v1` | dimensionless | Native GTSMR ASCII TAF. GeoTIFF cell values are dimensionless adjustment factors. |
| `bom.pmp.method-zones` | `bom.pmp.method-zones-v1` | native GDA94 coordinates and original attributes | Native GSAM CD method-zone shapefile. GeoPackage geometry uses geographic coordinate units (degrees) in EPSG:4283. Preserve original attributes, including the `PMP_ZONE` and `Area` fields, under their source semantics. |
| `bom.gsdm.duration-limits` | `bom.gsdm.duration-limits-v1` | native GDA94 coordinates and original attributes | Native GSAM CD GSDM duration-limit shapefile. GeoPackage geographic coordinates are in degrees in EPSG:4283. Preserve original `GSDM_Limit` labels. |
| `bom.pmp.applicability-rules` | `bom.pmp.applicability-rules-v1` | metres for screening distances, square kilometres for areas, seconds for durations | GSDM, GTSMR, GSAM and HRS7 documentation and native zone and limit members. Screening distances in m, areas in km² and durations in integer s. Retain boundary and duration qualifications. |
| `gsam.depth-area.coastal` | `gsam.depth-area-v1` | mm | GSAM October 2006 coastal summer and autumn workbooks. Integer durations in s, ordinary areas in km² and depths in mm. Preserve season and source missingness. |
| `gsam.temporal.coastal` | `pmp.temporal-v1` | fraction | GSAM coastal temporal workbooks. Standard areas in km² and applicable pattern/source durations in integer s. Normalised time and cumulative burst fractions use 0–1 axes. |
| `gsam.depth-area.inland` | `gsam.depth-area-v1` | mm | GSAM October 2006 inland summer and autumn workbooks. Integer durations in s, ordinary areas in km² and depths in mm. Preserve season and source missingness. |
| `gsam.temporal.inland` | `pmp.temporal-v1` | fraction | GSAM inland temporal workbooks. Standard areas in km² and applicable pattern/source durations in integer s. Normalised time and cumulative burst fractions use 0–1 axes. |
| `bom.gsam.epw.autumn` | `bom.native-grid-v1` | mm | Native GSAM autumn ASCII EPW. GeoTIFF cell values are EPW depths in mm. |
| `bom.gsam.taf` | `bom.native-grid-v1` | dimensionless | Native GSAM ASCII TAF. GeoTIFF cell values are dimensionless adjustment factors. |

The PMP temporal schema stores `time_fractions` and
`cumulative_fractions`. A wet interval receives the difference between
adjacent cumulative fractions multiplied by the selected burst depth.
Equal adjacent cumulative fractions preserve a dry interval. The manifest
labels `fraction` and `dimensionless fractions` describe the same
representation. GTSMR and GSAM workbook preparation preserves the source
clock and standard area, with documented closure checks and normalisation.
GTSMR 12-hour alternatives retain source duration and selection qualifications.
See [GTSMR temporal preparation](TEMPORAL_PREPARATION.md) and
[GSAM preparation](GSAM_PREPARATION.md).

For native PMP spatial data, the adopted EPSG:4283 assignment preserves
numeric coordinates, grid registration, cell values and masks. Treat it as
the documented working datum assumption for the specified BoM sources.
The CRS describes geometry or grid axes. EPW depths and DAF/TAF factors
derive their units from the resource type. Preserve NoData and respect
method, region and season. Compute engineering area and distance using the
applicable metric procedure. See the [initial spatial contracts](INITIAL_RESOURCE_CONTRACTS.md#first-profile-selection).

## Separate profiles and verified donors

These families have separate release or donor identities. Consult their
exact profile manifests and acceptance records for distribution status.

| Resource family | Source and manifest evidence | Prepared field units and meaning |
| --- | --- | --- |
| `gsam.preburst.{zone}.{hours}h` / `gsam.preburst-v1` | BoM GSAM historical annual coastal and inland pre-burst XLS. The `bom-gsam-preburst` 1.3.1 supplement acceptance pins manifest SHA-256 `d420cd8f44872ca26eb110b5556a15f764b1de83d3db84ac741d6c35f5934415`. Preparation declares `percent of burst`. [Preparation](GSAM_PREPARATION.md#gsam-pre-burst-supplement-131) · [Acceptance](GSAM_PREBURST_ACCEPTANCE.md) · [Payload schema](../schemas/payloads/gsam.preburst-v1.json) | `burst_duration_s`, `start_s` and `width_s` use integer seconds. Negative starts are relative to burst start. Three-hour intervals preserve the source `increment_pct` and `cumulative_pct` as decimal strings at 0.01 percentage point precision. Both percentages refer to the associated burst depth. Divide each incremental percentage by 100 and multiply by that depth for antecedent interval depth. The cumulative column is a separate published value subject to source rounding. Preserve the terminal total and any residual. Normalising to 100 would change the implied antecedent depth. |
| `arr.tp.point.patterns`, `arr.tp.areal.patterns` / corresponding `-v1` schemas | ARR Data Hub 2016_v2 point and areal Increments CSV members. The verified donor inventory pins manifest SHA-256 `16224ab67f20e0d642837be20a51cd2ba45413ce48b1e81f4c531d3eaa3af15e` and exact Parquet paths, hashes and schema identities. [Donor inventory](evidence/arr-temporal-patterns-donor-inventory.json) · [Arrow contract](ARR_TEMPORAL_PATTERN_ADMISSION.md) | `increments_percent` is a variable-length array of float64 source incremental percentages. `duration_minutes` and `timestep_minutes` are integer minutes. Areal `area_km2` is in km² with null AEP category. Point rows carry the source AEP category string and null area. Source sum residuals survive conversion. Preserve them in canonical storage. |
| `arr.tp.point.allstats`, `arr.tp.areal.allstats` / corresponding `-v1` schemas | Companion ARR Data Hub AllStats CSV members in the same manifest and inventory. [Arrow contract](ARR_TEMPORAL_PATTERN_ADMISSION.md) | Source statistics remain strings under source-prefixed headings, with original field semantics and units. The tables have no single numeric unit. Resolve archive, family and member provenance for any association. EventID alone is insufficient. |
| `arr.climate.loss-rates` / `arr.climate.loss-rates-v1` | ARR Book 1 v4.2 Table 1.6.3, corroborated by Wasko et al. (2024) Table 2. Historical donor manifest declares `%/degC` and pins the exact JSON. [Manifest snapshot](evidence/arr-loss-rates-manifest-audit.json) · [Payload schema](../schemas/payloads/arr.climate.loss-rates-v1.json) · [Admission](ARR_LOSS_RATE_ADMISSION.md) | Seven ordered region groups. Each has independent signed lower, central and upper coefficients for initial loss (`il`) and continuing loss (`cl`), in percent change per °C of global warming relative to 1961–1990. Preserve negative bounds. IL and CL rates are coefficients, with no provider geography or site loss values carried in the payload. |

Apply warming and coefficient baselines explicitly. A temperature increment
in °C and a rate in percent per °C yield a percentage change under simple
scaling. Apply the governing ARR equation, converting its percent term
once to a dimensionless quantity. Rates, changes and resulting multipliers
have distinct meanings. Retain the selected duration, region, uncertainty
choice and baseline alongside derived results. See
[scenario table preparation](SCENARIO_PREPARATION.md) and
[loss-rate preparation](ARR_LOSS_RATE_PREPARATION.md).
