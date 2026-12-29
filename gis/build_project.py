"""Generate a portable, optional QGIS viewer from prepared local GIS resources.

Run with a QGIS 4+ Python environment. The viewer is optional.
The viewer directory must be separate from an immutable installed data profile.
"""

import argparse
import os
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
from uuid import uuid4
from xml.dom import minidom

DEFAULT_GPKG = "resources/pmp_boundaries.gpkg"
PROJECT_NAME = "pmp-gis.qgs"
CRS = "EPSG:4283"
LIMIT_STYLES = {
    "3 hour Limit Line": ("40,91,156,255", "solid"),
    "6 hour Limit Line": ("157,53,49,255", "dash"),
    "30° South Limit Line": ("70,70,70,255", "dot"),
}
ZONE_COLOURS = (
    "68,125,176,95",
    "46,150,112,95",
    "210,150,55,95",
    "148,101,178,95",
    "197,104,110,95",
    "90,165,175,95",
    "130,120,90,95",
    "100,115,140,95",
)
UNLABELLED = "(unlabelled)"


def local_file(root: Path, relative: str, suffixes: set[str]) -> Path:
    """Resolve an allowed local companion resource within the project directory."""
    portable = PurePosixPath(relative)
    if (
        not relative
        or "\\" in relative
        or ":" in relative
        or "|" in relative
        or portable.is_absolute()
        or ".." in portable.parts
    ):
        raise ValueError(f"Expected a relative local viewer path: {relative}")
    source = (root / portable).resolve(strict=True)
    if not source.is_relative_to(root.resolve()) or not source.is_file() or source.suffix.lower() not in suffixes:
        raise ValueError(f"Invalid viewer resource: {relative}")
    if "|" in str(source):
        raise ValueError(f"Unsupported provider separator in path: {source}")
    return source


def verify_project_paths(path: Path, expected: set[tuple[str, str]]) -> None:
    """Verify serialized QGIS layer paths and identifiers."""
    project = ET.parse(path).getroot()
    actual: list[tuple[str, str]] = []
    for layer in project.findall("./projectlayers/maplayer"):
        provider = layer.findtext("provider", "")
        source = layer.findtext("datasource", "")
        if provider not in {"ogr", "gdal"}:
            raise ValueError(f"Unexpected QGIS provider: {provider}")
        filename, separator, options = source.partition("|")
        suffixes = {".gpkg"} if provider == "ogr" else {".tif", ".tiff"}
        resolved = local_file(path.parent, filename, suffixes)
        relative = resolved.relative_to(path.parent.resolve()).as_posix()
        actual.append((provider, relative + separator + options))
    if len(actual) != len(expected) or set(actual) != expected:
        raise ValueError("QGIS project references do not match the selected local resources")


def remove_project_identity(path: Path) -> None:
    """Remove transient project identity metadata from the serialized viewer."""
    with minidom.parse(str(path)) as document:
        root = document.documentElement
        for name in ("saveUser", "saveUserFull", "saveDateTime"):
            if root.hasAttribute(name):
                root.removeAttribute(name)
        for metadata in root.getElementsByTagName("projectMetadata"):
            for node in list(metadata.childNodes):
                if node.nodeName in {"author", "creation", "creationDateTime"}:
                    metadata.removeChild(node).unlink()
        path.write_bytes(document.toxml(encoding="utf-8"))


def build_project(
    root: Path,
    zones_file: str = DEFAULT_GPKG,
    limits_file: str = DEFAULT_GPKG,
    grids: tuple[str, ...] = (),
) -> Path:
    """Build and verify a relocatable QGIS viewer.

    Parameters
    ----------
    root : Path
        Delivery directory containing the local GIS layers.
    zones_file : str, optional
        Relative GeoPackage path for PMP method zones.
    limits_file : str, optional
        Relative GeoPackage path for GSDM duration limits.
    grids : tuple[str, ...], optional
        Selected relative raster paths.

    Returns
    -------
    Path
        Path to the verified QGIS project in the delivery directory.

    Raises
    ------
    FileExistsError
        If the project path already exists.

    Notes
    -----
    The builder requires a QGIS Python environment. See gis/README.md.
    """
    from qgis.core import (
        Qgis,
        QgsCategorizedSymbolRenderer,
        QgsCoordinateReferenceSystem,
        QgsFeatureRequest,
        QgsFillSymbol,
        QgsLineSymbol,
        QgsProject,
        QgsRasterLayer,
        QgsRectangle,
        QgsReferencedRectangle,
        QgsRendererCategory,
        QgsVariantUtils,
        QgsVectorLayer,
        QgsWkbTypes,
    )

    root = root.resolve(strict=True)
    output = root / PROJECT_NAME
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Refusing to replace {output}")
    zones_path = local_file(root, zones_file, {".gpkg"})
    limits_path = local_file(root, limits_file, {".gpkg"})
    grid_paths = [local_file(root, grid, {".tif", ".tiff"}) for grid in grids]
    if len(set(grid_paths)) != len(grid_paths):
        raise ValueError("Duplicate raster inputs")

    temporary = root / f".viewer-{uuid4().hex}.qgs"
    attachments = temporary.with_name(f"{temporary.stem}_attachments.zip")
    project = QgsProject()
    try:
        project.setFileName(str(temporary))
        project.setFilePathStorage(Qgis.FilePathType.Relative)
        # All symbols are inline. The default style database would add a sidecar.
        project.styleSettings().removeProjectStyle()
        for attachment in project.attachedFiles():
            project.removeAttachedFile(attachment)
        project.setTitle("Australian PMP reference GIS — BoM source geometries")
        crs = QgsCoordinateReferenceSystem(CRS)
        project.setCrs(crs)
        metadata = project.metadata()
        metadata.setAbstract(
            "Optional visualisation of prepared Bureau of Meteorology PMP reference data. "
            "See the accompanying source notices and provenance. Original overlaps and unlabelled "
            "features are retained. Display colours and line styles do not establish method precedence, "
            "duration interpolation or site applicability. Data are not official QGIS cartography."
        )
        project.setMetadata(metadata)

        zones = QgsVectorLayer(f"{zones_path}|layername=pmp_zones", "PMP method and transition zones", "ogr")
        limits = QgsVectorLayer(f"{limits_path}|layername=gsdm_limits", "GSDM duration-limit boundaries", "ogr")
        for layer, geometry, fields, count in (
            (zones, QgsWkbTypes.PolygonGeometry, {"PMP_ZONE", "Area"}, 8),
            (limits, QgsWkbTypes.LineGeometry, {"GSDM_Limit"}, 3),
        ):
            if (
                not layer.isValid()
                or layer.geometryType() != geometry
                or layer.crs().authid() != CRS
                or not fields <= set(layer.fields().names())
                or layer.featureCount() != count
            ):
                raise ValueError(f"Unexpected official vector structure: {layer.name()}")
            layer.setReadOnly(True)

        raw_labels = [
            "" if QgsVariantUtils.isNull(feature["PMP_ZONE"]) else str(feature["PMP_ZONE"])
            for feature in zones.getFeatures()
        ]
        if sum(not label.strip() for label in raw_labels) != 1:
            raise ValueError("Expected exactly one unlabelled method-zone feature")
        labels = sorted({label.strip() or UNLABELLED for label in raw_labels})
        if sum("transition" in label.casefold() for label in labels) != 2:
            raise ValueError("Expected two named transition-zone categories")

        zone_categories = []
        for index, label in enumerate(labels):
            transition = "transition" in label.casefold()
            unlabelled = label == UNLABELLED
            colour = "95,95,95,90" if unlabelled else ZONE_COLOURS[index % len(ZONE_COLOURS)]
            symbol = QgsFillSymbol.createSimple(
                {
                    "color": colour,
                    "style": "diagonal_x" if unlabelled else ("b_diagonal" if transition else "solid"),
                    "outline_color": "65,65,65,210",
                    "outline_style": "dash" if unlabelled else "solid",
                    "outline_width": "0.25",
                }
            )
            legend = "Unlabelled — no method assignment" if unlabelled else label
            zone_categories.append(QgsRendererCategory(label, symbol, legend))
        expression = (
            'CASE WHEN "PMP_ZONE" IS NULL OR trim("PMP_ZONE") = \'\' THEN \'(unlabelled)\' ELSE trim("PMP_ZONE") END'
        )
        zone_renderer = QgsCategorizedSymbolRenderer(expression, zone_categories)
        # Keep transition hatching and the unlabelled outline above the method fills.
        display_order = QgsFeatureRequest.OrderByClause(
            """CASE WHEN lower("PMP_ZONE") LIKE '%transition%' OR trim("PMP_ZONE") = '' THEN 1 ELSE 0 END"""
        )
        zone_renderer.setOrderBy(QgsFeatureRequest.OrderBy([display_order]))
        zone_renderer.setOrderByEnabled(True)
        zones.setRenderer(zone_renderer)

        limit_labels = [str(feature["GSDM_Limit"]) for feature in limits.getFeatures()]
        if set(limit_labels) != LIMIT_STYLES.keys():
            raise ValueError("Unexpected duration-limit labels")
        limit_categories = [
            QgsRendererCategory(
                label,
                QgsLineSymbol.createSimple({"line_color": colour, "line_style": style, "line_width": "0.6"}),
                label,
            )
            for label, (colour, style) in LIMIT_STYLES.items()
        ]
        limits.setRenderer(QgsCategorizedSymbolRenderer("GSDM_Limit", limit_categories))

        tree = project.layerTreeRoot()
        expected = {
            ("ogr", zones_path.relative_to(root).as_posix() + "|layername=pmp_zones"),
            ("ogr", limits_path.relative_to(root).as_posix() + "|layername=gsdm_limits"),
        }
        for layer in (limits, zones):
            project.addMapLayer(layer, False)
            tree.addLayer(layer)
        if grid_paths:
            group = tree.addGroup("Prepared adjustment grids (optional)")
            for grid_path in grid_paths:
                raster = QgsRasterLayer(str(grid_path), grid_path.stem, "gdal")
                if not raster.isValid() or not raster.crs().isValid():
                    raise ValueError(f"Invalid or unreferenced prepared grid: {grid_path.name}")
                project.addMapLayer(raster, False)
                group.addLayer(raster).setItemVisibilityChecked(False)
                expected.add(("gdal", grid_path.relative_to(root).as_posix()))
            group.setItemVisibilityChecked(False)

        extent = QgsRectangle(zones.extent())
        extent.combineExtentWith(limits.extent())
        extent.scale(1.03)
        project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent, crs))

        if not project.write():
            raise RuntimeError(f"QGIS could not write {temporary}")
        if attachments.exists():
            raise RuntimeError("The portable QGIS project unexpectedly requires an attachment")
        remove_project_identity(temporary)
        verify_project_paths(temporary, expected)
        # Same parent directory means all relative data references remain valid.
        # Do not overwrite an existing project, even if another writer created it.
        with output.open("xb") as stream:
            try:
                stream.write(temporary.read_bytes())
            except BaseException:
                stream.close()
                output.unlink()
                raise
    finally:
        project.clear()
        temporary.unlink(missing_ok=True)
        attachments.unlink(missing_ok=True)
    return output


def main() -> None:
    """Run the build project command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("viewer_directory", type=Path)
    parser.add_argument("--zones-file", default=DEFAULT_GPKG)
    parser.add_argument("--limits-file", default=DEFAULT_GPKG)
    parser.add_argument("--grid", action="append", default=[], help="Relative path to a qualified prepared GeoTIFF")
    args = parser.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    # GDAL raster statistics can otherwise write PAM sidecars beside prepared grids.
    os.environ.setdefault("GDAL_PAM_ENABLED", "NO")
    from qgis.core import QgsApplication

    app = QgsApplication([], False)
    if prefix := os.environ.get("QGIS_PREFIX_PATH"):
        app.setPrefixPath(prefix, True)
    app.initQgis()
    try:
        print(build_project(args.viewer_directory, args.zones_file, args.limits_file, tuple(args.grid)))
    finally:
        app.exitQgis()


if __name__ == "__main__":
    main()
