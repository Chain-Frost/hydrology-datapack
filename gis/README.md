# Optional QGIS viewer

Part of [Toolkit #25](https://github.com/Chain-Frost/pmp-toolkit/issues/25), alongside [#27](https://github.com/Chain-Frost/pmp-toolkit/issues/27) for qualified grids. This is a development/release utility, not a Toolkit dependency or calculation engine.

## Authoritative native vectors

The owner-supplied 28 November 2026 local audit identifies the following publisher data:

| Prepared layer | Official source | Native CRS | Features |
| --- | --- | --- | ---: |
| `pmp_zones` | GSAM October 2006, `pmp_zones/pmp_zones.shp` | GDA94 (EPSG:4283) | 8 |
| `gsdm_limits` | GSAM October 2006, `pmp_zones/gsdm_limits.shp` (GIS form of GSDM Figure 2) | GDA94 (EPSG:4283) | 3 |

The method-zone SHP/SHX/DBF match the GTSMR September 2005 copies (`pmp_zones/zones_all`) byte-for-byte; use the GSAM copy for its projection. Preserve both transition features, all overlaps, original polygon/multipart encoding semantics, all `PMP_ZONE` and `Area` values, including the blank label and sentinel, and all three `GSDM_Limit` features. Do not invent labels, dissolve overlaps, fill gaps, simplify, repair or reproject the input geometries. Validate geometry and attribute parity at zero tolerance after normalization of ring/part order and encoding. The blank label must stay blank in the canonical copy, not be replaced with a method or SQL NULL. The two duration boundaries are disjoint multipart lines; the 30°S line is separate. No choice of scientific distance convention or overlap precedence is made by this viewer.

No native layer bytes are included in this tooling PR. Reuse the locally verified conversion evidence. Do not digitise these maps again. Coordinate stable resource IDs and payload schemas with Toolkit #4/#6 and use the Datapack manifest envelope. The canonical proposed compact file is `resources/pmp_boundaries.gpkg`, with both layer names above. Record source and prepared SHA-256, source notice, format/driver versions and independent review. A multi-layer GeoPackage must preserve the parity of both locally verified conversions.

## Portable companion

The current v1 pack contract requires exactly its declared scientific resources, source notices and verification records. It does not admit QGS files as scientific resources. Do not change that contract or write inside an installed immutable profile just to add a viewer. Instead, prepare a separate version-pinned GIS viewer companion from **byte-identical copies** of canonical prepared resources:

```text
pmp-datapack-VERSION-gis-viewer/
  pmp-gis.qgs
  resources/
    pmp_boundaries.gpkg
  THIRD_PARTY_NOTICES.md
  notices/
    ...
  verification/
    ...
  README.md
  viewer-checksums.json
```

Copy applicable notices and rights-cleared verification metadata. Record pack version/profile, exact resource IDs, canonical file hashes, QGIS version and all viewer file sizes/hashes in the companion receipt; independently pin the companion ZIP digest in the release acceptance record. Include only approved assets in any public release. The owner has directed redistribution of the prepared GIS vectors. Record that scope and the actual item-specific rights basis, notices and disclaimers under Toolkit #3; this direction does not establish a grant for source archives, workbooks, or all national rasters. Public release still requires the existing admission and owner release gates.

From the repository root, in a QGIS 3.40+ Python environment (e.g. the QGIS/OSGeo4W shell, not the ordinary Toolkit virtual environment):

```sh
python -m gis.build_project PATH_TO_VIEWER_DIRECTORY
```

If the two canonical layers are stored in separate files, pass `--zones-file resources/pmp_zones.gpkg --limits-file resources/gsdm_limits.gpkg`. Layer names still must match the prepared schema. Add already qualified GeoTIFFs explicitly with repeated `--grid resources/NAME.tif` options when a local viewer includes them. The first public viewer need not duplicate large national raster assets; build a local extended viewer or separately version a justified raster companion later. Never include grids with unresolved datum or numeric-value preservation.

The generator uses the original GDA94 map CRS, categorized translucent polygon styles, hatched transitions, explicit unlabelled styling and distinct 3-hour, 6-hour and 30°S line styles. Optional grids load unchecked to avoid obscuring the vectors. It refuses external input references and checks the saved XML references are relative and local. QGIS styling is for display only, not scientific classification or duration interpolation. Users open `pmp-gis.qgs` after extracting the whole companion folder; no plugin, internet connection or original BoM file is required.

## Acceptance before publication

- Run `python -m unittest discover -s gis -p "test_*.py"` for portable path and project-source checks.
- With real QGIS, generate the project from admitted prepared assets and reopen it. Confirm both layers are valid, the exact counts/fields/CRS above, all categories and overlaps visible, the missing category identified, and initial extent suitable for Australia. Check each optional raster's valid provider, evidenced CRS, units and display range. Test a moved copy in a directory containing spaces, with no access to original preparation paths or network. Inspect the QGS for private local paths and personal metadata. Preserve source-layer bytes before and after generating/opening the project.
- Independently review the conversion and compare the viewer copy hashes to the admitted pack manifest. Test that the normal Toolkit install/verification still passes unchanged. Capture versioned hashes, QGIS versions and screenshots for public-safe evidence. No generated GIS assets or release until rights and scientific admission are recorded.
- Store the original source drop outside version control; `ref/` is ignored as a safeguard. Keep unadmitted viewer builds under ignored `work/` or outside the checkout.

[BoM GSAM information](https://www.bom.gov.au/water/designRainfalls/pmp/gsam_cd.shtml) · [GTSMR errata](https://www.bom.gov.au/water/designRainfalls/pmp/gtsmr_cd.shtml) · [GSDM manual](https://www.bom.gov.au/water/designRainfalls/document/GSDM.pdf) · [BoM copyright](https://www.bom.gov.au/copyright)
