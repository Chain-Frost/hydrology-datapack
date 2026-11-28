"""Pure-Python checks; actual project generation requires a QGIS installation."""

import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from gis.build_project import local_file, remove_project_identity, verify_project_paths


class ViewerPathsTest(unittest.TestCase):
    def test_project_identity_removed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.qgs"
            path.write_text(
                '<!DOCTYPE qgis><qgis saveUser="account" saveUserFull="Personal Name" saveDateTime="today">'
                "<projectMetadata><author>Personal Name</author><creation>today</creation>"
                "<abstract>Source attribution</abstract></projectMetadata></qgis>",
                encoding="utf-8",
            )
            remove_project_identity(path)
            result = path.read_text(encoding="utf-8")
            self.assertIn("<!DOCTYPE qgis>", result)
            root = ET.fromstring(result)
            self.assertEqual(root.attrib, {})
            self.assertIsNone(root.find("./projectMetadata/author"))
            self.assertIsNone(root.find("./projectMetadata/creation"))
            self.assertEqual(root.findtext("./projectMetadata/abstract"), "Source attribution")

    def test_local_resources_and_refusals(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "resources"
            data.mkdir()
            gpkg = data / "pmp_boundaries.gpkg"
            gpkg.touch()
            self.assertEqual(local_file(root, "./resources/pmp_boundaries.gpkg", {".gpkg"}), gpkg.resolve())
            for invalid in (
                "../elsewhere.gpkg",
                str(gpkg.resolve()),
                "C:/originals/pmp_zones.gpkg",
                "resources\\pmp_boundaries.gpkg",
                "resources/pmp_boundaries.gpkg|layername=other",
                "https://example.invalid/file.gpkg",
            ):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    local_file(root, invalid, {".gpkg"})
            with self.assertRaises(ValueError):
                local_file(root, "resources/pmp_boundaries.gpkg", {".tif"})

    def test_relative_project_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "resources"
            data.mkdir()
            gpkg = data / "pmp_boundaries.gpkg"
            gpkg.touch()
            path = root / "test.qgs"
            doc = ET.Element("qgis")
            layers = ET.SubElement(doc, "projectlayers")
            layer = ET.SubElement(layers, "maplayer")
            ET.SubElement(layer, "provider").text = "ogr"
            source = ET.SubElement(layer, "datasource")
            source.text = "./resources/pmp_boundaries.gpkg|layername=pmp_zones"
            ET.ElementTree(doc).write(path)
            expected = {("ogr", "resources/pmp_boundaries.gpkg|layername=pmp_zones")}
            verify_project_paths(path, expected)

            source.text = str(gpkg.resolve()) + "|layername=pmp_zones"
            ET.ElementTree(doc).write(path)
            with self.assertRaises(ValueError):
                verify_project_paths(path, expected)

            source.text = "./resources/pmp_boundaries.gpkg|layername=wrong"
            ET.ElementTree(doc).write(path)
            with self.assertRaises(ValueError):
                verify_project_paths(path, expected)

            source.text = "./resources/pmp_boundaries.gpkg|layername=pmp_zones"
            ET.SubElement(layers, "maplayer").append(ET.Element("provider"))
            ET.ElementTree(doc).write(path)
            with self.assertRaises(ValueError):
                verify_project_paths(path, expected)


if __name__ == "__main__":
    unittest.main()
