"""Synthetic preparation controls. Resource metadata is checked before publication."""

from pathlib import Path
from zipfile import ZipFile

import pytest

from tools.contract import PackError, json_bytes, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.verification.demo_pack import stage_synthetic


@pytest.mark.parametrize(
    ("identifier", "schema", "valid", "wrong"),
    [
        ("gsdm.dda", "gsdm.dda-v1", "mm", "m"),
        ("gsdm.table2", "gsdm.table2-v1", "mm", "mm/h"),
        ("gsam.depth-area.inland", "gsam.depth-area-v1", "mm", "cm"),
        ("gtsmr.depth-area.coastal-annual", "gtsmr.depth-area-v1", "mm", "mm/h"),
        ("bom.ifd.wa.2016.depths", "bom.ifd.wa.2016.netcdf-v1", "mm", "mm/h"),
        ("gsdm.spatial-template", "gsdm.spatial-template-v2", "m", "km"),
        ("bom.epw.annual", "bom.native-grid-v1", "mm", "dimensionless"),
        ("bom.gtsmr.epw.winter", "bom.native-grid-v1", "mm", "m"),
        ("bom.gsam.epw.autumn", "bom.native-grid-v1", "mm", "fraction"),
        ("bom.gtsmr.daf", "bom.native-grid-v1", "dimensionless", "%"),
        ("bom.gtsmr.taf", "bom.native-grid-v1", "dimensionless", "mm"),
        ("bom.gsam.taf", "bom.native-grid-v1", "dimensionless", "mm"),
        ("gsam.preburst.coastal.24h", "gsam.preburst-v1", "percent of burst", "%"),
        ("gsdm.monthly-moisture", "gsdm.monthly-moisture-v1", "%", "fraction"),
        ("arr.climate.rainfall-rates", "arr.climate.rainfall-rates-v1", "%/degC", "degC"),
        ("arr.climate.loss-rates", "arr.climate.loss-rates-v1", "%/degC", "%"),
        ("arr.climate.global-warming", "arr.climate.global-warming-v1", "degC", "%/degC"),
    ],
)
def test_unit_contract(tmp_path: Path, identifier: str, schema: str, valid: str, wrong: str) -> None:
    stage_synthetic(tmp_path, "0.1.0-synthetic.1")
    manifest = parse_manifest((tmp_path / "manifest.json").read_bytes())
    resource = manifest["resources"][0]
    resource.update(id=identifier, schema=schema, units=valid)
    assert parse_manifest(json_bytes(manifest)) == manifest
    resource["units"] = wrong
    with pytest.raises(PackError, match="expected units") as error:
        parse_manifest(json_bytes(manifest))
    assert identifier in str(error.value)


@pytest.mark.parametrize("label", ["dimensionless fractions", "fraction", "dimensionless"])
def test_temporal_labels_preserved_at_build(tmp_path: Path, label: str) -> None:
    staged = tmp_path / "stage"
    stage_synthetic(staged, "0.1.0-synthetic.1")
    path = staged / "manifest.json"
    manifest = parse_manifest(path.read_bytes())
    item = manifest["resources"][0]
    item.update(id="gsdm.temporal", schema="pmp.temporal-v1", units=label)
    path.write_bytes(json_bytes(manifest))
    archive, _ = build_pack(staged, tmp_path / "accepted")
    with ZipFile(archive) as bundle:
        assert bundle.read("manifest.json") == path.read_bytes()
        assert bundle.read(item["path"]) == (staged / item["path"]).read_bytes()
    item["units"] = "percent of burst"
    path.write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="gsdm.temporal"):
        build_pack(staged, tmp_path / "rejected")
    assert not (tmp_path / "rejected").exists()


@pytest.mark.parametrize("declaration", [None, "  "])
def test_missing_or_blank_units(tmp_path: Path, declaration: str | None) -> None:
    stage_synthetic(tmp_path, "0.1.0-synthetic.1")
    manifest = parse_manifest((tmp_path / "manifest.json").read_bytes())
    item = dict(manifest["resources"][0])
    if declaration is None:
        del item["units"]
    else:
        item["units"] = declaration
    with pytest.raises(PackError, match="units"):
        parse_manifest(json_bytes({**manifest, "resources": [item]}))


def test_percent_source_has_distinct_arr_and_pmp_representations() -> None:
    from decimal import Decimal
    from fractions import Fraction

    from tools.preparation.arr_patterns import parse_increments
    from tools.preparation.temporal_patterns import prepare_percentages

    source = b"EventID,Duration,TimeStep,Region,Area,Increments\n1,15,5,Fixture,25,40,0,60\n"
    (arr,) = parse_increments(source, "Areal", "CS", "Increments.csv")
    assert (arr["duration_minutes"], arr["timestep_minutes"], arr["area_km2"]) == (15, 5, 25)
    assert arr["increments_percent"] == [40, 0, 60]
    # Independently supplied, equal numbers in a PMP percentage worksheet.
    pmp = prepare_percentages(
        [Decimal("40"), Decimal("0"), Decimal("60")],
        source_formats=("General", "General", "General"),
        expected_intervals=3,
    )
    assert pmp.original_total == 100
    assert pmp.cumulative_fractions == (0, Fraction(2, 5), Fraction(2, 5), 1)
