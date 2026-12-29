# Optional QGIS viewer

Part of [Toolkit #25](https://github.com/Chain-Frost/pmp-toolkit/issues/25), alongside [#27](https://github.com/Chain-Frost/pmp-toolkit/issues/27) for qualified grids. This is a development/release utility, not a Toolkit dependency or calculation engine.

For the current download, extract the [v1.4.0 complete ZIP](../README.md#download-and-use-v140)
and open the top-level `pmp-gis.qgs`. Keep its relative data paths intact.

## Authoritative native vectors

The owner-supplied 28 November 2026 local audit identifies the following publisher data:

| Prepared layer | Official source | Adopted CRS (assumed) | Features |
| --- | --- | --- | ---: |
| `pmp_zones` | GSAM October 2006, `pmp_zones/pmp_zones.shp` | GDA94 (EPSG:4283) | 8 |
| `gsdm_limits` | GSAM October 2006, `pmp_zones/gsdm_limits.shp` (GIS form of GSDM Figure 2) | GDA94 (EPSG:4283) | 3 |

The method-zone SHP/SHX/DBF match the GTSMR September 2005 copies (`pmp_zones/zones_all`) byte-for-byte; use the GSAM copy as the canonical source, with owner-adopted EPSG:4283 metadata. Preserve both transition features, all overlaps, original polygon/multipart encoding semantics, all `PMP_ZONE` and `Area` values, including the blank label and sentinel, and all three `GSDM_Limit` features. Do not invent labels, dissolve overlaps, fill gaps, simplify, repair or reproject the input geometries. Validate geometry and attribute parity at zero tolerance after normalization of ring/part order and encoding. The blank label must stay blank in the canonical copy, not be replaced with a method or SQL NULL. The two duration boundaries are disjoint multipart lines; the 30°S line is separate. No choice of scientific distance convention or overlap precedence is made by this viewer.

The canonical file is `resources/pmp_boundaries.gpkg`. Assemble it from the two verified conversion files in a private work directory, using a new output file:

```sh
ogr2ogr -f GPKG -preserve_fid -nln pmp_zones pmp_boundaries.gpkg VERIFIED_ZONES.gpkg gsam_method_zones
ogr2ogr -update -preserve_fid -nln gsdm_limits pmp_boundaries.gpkg VERIFIED_LIMITS.gpkg gsdm_duration_limits
```

Compare both layers directly with the GSAM sources and the verified conversions before reusing the file. Record source and prepared SHA-256, source notices, format and driver versions, and independent review. Coordinate stable resource IDs and payload schemas with Toolkit #4/#6 and use the Datapack manifest envelope.

## CRS assignment policy

[Owner decision](https://github.com/Chain-Frost/pmp-toolkit/issues/27#issuecomment-7242712454): assign EPSG:4283 to the
original PMP vector and raster coordinates. This is a documented engineering
assumption, not confirmed publisher CRS metadata. The earlier report of
original projection files conflicts with the owner's source inspection.
Preserve the existing EPSG:4283 GeoPackage, coordinates and attributes; do
not transform. The four earlier WGS84-tagged TIFFs require metadata-only
assignment to EPSG:4283 on new versioned copies, with unchanged registration,
values and masks. Reference those exact prepared files in the release viewer.
Do not rewrite data inside an admitted profile. Source datum research does not
block the adopted assumption; preserve scientific and release review gates.

## Historical standalone companion layout

The owner has confirmed that the national EPW and other adjustment datasets will be distributed as prepared GeoTIFFs in versioned Datapack releases (Toolkit #27/#28). The QGIS project must load **the same canonical GeoPackage and every admitted, published relevant GeoTIFF**. Do not generate second display-only rasters or require a second download of the scientific datasets.

The v2 pack contract requires exactly its declared scientific resources, source notices and verification records. It does not admit QGS files as scientific resources. Provide a small, separately versioned QGIS companion asset, proposed as `hydrology-datapack-VERSION-qgis.zip`, containing the actual generated `pmp-gis.qgs`, viewing instructions, checksum receipt and applicable project/source attribution. Do not modify the installer contract or an immutable installed profile to add the viewer.

Extract the QGIS companion at a common release directory and unpack each required, verified data profile under `profiles/PROFILE/`. The following names are illustrative: use the actual released profile names, manifest resource paths and exact version, not an independently maintained naming scheme.

```text
hydrology-datapack-VERSION/
  pmp-gis.qgs
  README.md
  viewer-checksums.json
  profiles/
    vectors/
      manifest.json
      resources/
        pmp_boundaries.gpkg
      THIRD_PARTY_NOTICES.md
      notices/
      verification/
    spatial/
      manifest.json
      resources/
        annual_epw.tif
        winter_epw.tif
        ...
      THIRD_PARTY_NOTICES.md
      notices/
      verification/
```

The profile directories above contain the canonical release ZIP contents, not extra copies distributed in the QGIS companion. Use exactly the published data assets and their pinned indices. The companion receipt identifies the pack version, required profiles, profile asset/index/manifest digests, exact resource IDs, canonical relative paths and SHA-256 values, QGIS version and companion file hashes (excluding the receipt itself); independently pin the companion ZIP digest in the release acceptance record. Verify all referenced resources before opening. Preserve all applicable notices in each profile. A vector-only local viewer remains possible, but the release companion should load all relevant qualified grids published for that version. Unqualified or unadmitted grids are omitted and explicitly listed as unavailable.

From the repository root, generate the companion in a QGIS 4+ Python environment such as the QGIS/OSGeo4W shell. Use the actual qualified release layout in place of the example paths below.

```sh
python -m gis.build_project PATH_TO_RELEASE_DIRECTORY --zones-file profiles/vectors/resources/pmp_boundaries.gpkg --limits-file profiles/vectors/resources/pmp_boundaries.gpkg --grid profiles/spatial/resources/annual_epw.tif --grid profiles/spatial/resources/winter_epw.tif
```

The layer names must match the prepared schema; repeat `--grid` for each qualified published grid, including relevant DAF, TAF and seasonal EPW. Coordinate the actual profile layout with #6/#27/#28. The simpler default `resources/pmp_boundaries.gpkg` layout remains supported for standalone local vector-only preparation. Only include grids prepared under the documented owner-adopted CRS with verified numeric-value preservation; do not resample or re-encode rasters for this viewer, or imply that rendering settings change the numerical data.

The CLI defaults `GDAL_PAM_ENABLED` to `NO` to keep QGIS raster statistics from adding auxiliary files alongside GeoTIFFs. If calling the generator from an existing QGIS process, use a writable staging directory with read-only release inputs or disable GDAL PAM before initializing QGIS.

The generator uses the adopted GDA94 map CRS, categorized translucent polygon styles, hatched transitions, explicit unlabelled styling and distinct 3-hour, 6-hour and 30°S line styles. Raster layers are initially unchecked so the vectors are visible. QGIS may reproject on the fly for display. The generator checks the saved data sources are relative and local, removes QGIS-generated account metadata and writes all styles inline. Open `pmp-gis.qgs` after extracting the companion and its pinned profiles. The project works offline without plugins or original BoM files.

The owner directs redistribution of the prepared GIS vectors and GeoTIFF release datasets. Record the actual item-specific rights basis, notices and disclaimers under Toolkit #3. This does not establish permission for redistribution of original archives or workbooks; the existing scientific admission and release approval gates still apply.

## Acceptance before publication

- Run `python -m unittest discover -s gis -p "test_*.py"` for portable path and project-source checks.
- With QGIS 4+, generate the project from admitted prepared assets and reopen it. Confirm both layers are valid, the exact counts/fields/CRS above, all categories and overlaps visible, the missing category identified, and initial extent suitable for Australia. Check each released relevant raster is loaded exactly once with a valid provider, evidenced CRS, units and display range. Compare the complete viewer layer inventory against the admitted release manifests. Test a moved copy in a directory containing spaces, with no access to original preparation paths or network. Inspect the QGS for private local paths and personal metadata. Preserve source-layer bytes before and after generating/opening the project.
- Independently review the conversion and compare all viewer-referenced data hashes to the admitted pack manifests; verify the companion includes no duplicate scientific data. Test that the normal Toolkit install/verification still passes unchanged. Capture versioned hashes, QGIS versions and screenshots for public-safe evidence. No generated GIS assets or release until rights and scientific admission are recorded.
- Store the original source drop outside version control; `ref/` is ignored as a safeguard. Keep unadmitted viewer builds under ignored `work/` or outside the checkout.

[BoM GSAM information](https://www.bom.gov.au/water/designRainfalls/pmp/gsam_cd.shtml) · [GTSMR errata](https://www.bom.gov.au/water/designRainfalls/pmp/gtsmr_cd.shtml) · [GSDM manual](https://www.bom.gov.au/water/designRainfalls/document/GSDM.pdf) · [BoM copyright](https://www.bom.gov.au/copyright)
