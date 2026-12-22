"""Fictional GSAM antecedent cells and synthetic transport only."""

from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest

from tools.contract import PackError, file_digest, json_bytes, parse_index, parse_manifest, read_json
from tools.preparation.build_pack import build_pack
from tools.preparation.gsam_depth_area import Zone
from tools.preparation.gsam_preburst import (
    SCHEMA_ID,
    Series,
    SourceRow,
    cumulative_residuals,
    prepare_series,
    validate_payload,
)
from tools.verification.demo_pack import TOOLKIT_VERSION, stage_synthetic
from tools.verification.reference_install import install, verify_installed

ROWS = (
    SourceRow(9, "1.11", "1.11", "A1", "B1", "C1"),
    SourceRow(6, "0.00", "1.11", "A2", "B2", "C2"),
    SourceRow(3, "2.22", "3.32", "A3", "B3", "C3"),
)


def _prepare(rows: tuple[SourceRow, ...] = ROWS, zone: Zone = "coastal", hours: int = 96) -> Series:
    return prepare_series(
        rows,
        workbook_sha256="a" * 64,
        sheet="Fiction",
        source_zone=zone,
        source_duration_h=hours,
        expected_zone="coastal",
        expected_duration_h=96,
    )


@pytest.mark.parametrize(
    ("zone", "hours", "count"),
    [
        ("coastal", 24, 11),
        ("coastal", 36, 9),
        ("coastal", 48, 7),
        ("coastal", 72, 5),
        ("coastal", 96, 3),
        ("inland", 24, 7),
        ("inland", 36, 6),
        ("inland", 48, 5),
        ("inland", 72, 2),
    ],
)
def test_all_clocks_and_independent_totals(zone: Zone, hours: int, count: int) -> None:
    series = prepare_series(
        [
            SourceRow(3 * (count - i), "1.00", f"{i + 1}.00", f"A{i + 1}", f"B{i + 1}", f"C{i + 1}")
            for i in range(count)
        ],
        workbook_sha256="b" * 64,
        sheet="Demo",
        source_zone=zone,
        source_duration_h=hours,
        expected_zone=zone,
        expected_duration_h=hours,
    )
    restored = validate_payload(read_json(json_bytes(series)), expected_zone=zone, expected_duration_h=hours)
    assert restored == series
    intervals = restored["intervals"]
    assert [row["start_s"] for row in intervals] == list(range(-10800 * count, 0, 10800))
    assert intervals[-1]["start_s"] + intervals[-1]["width_s"] == 0
    assert sum(float(row["increment_pct"]) for row in intervals) == count
    assert restored["burst_duration_s"] == hours * 3600


def test_display_rounding_preserves_original_tokens_cells_and_zero() -> None:
    series = _prepare()
    assert cumulative_residuals(series) == (0, 0, 1)
    assert series["intervals"][1]["increment_pct"] == "0.00"
    assert series["intervals"][2]["cumulative_pct"] == "3.32"
    assert series["intervals"][2]["cumulative_cell"] == "C3"
    assert json_bytes(_prepare()) == json_bytes(series)


@pytest.mark.parametrize("bad", ["nan", "inf", "-1.00", "1.1", "1.000", "0.1%", "1.00\n", "100.00", True, float("nan")])
def test_unverified_precision_or_nonfinite(bad: object) -> None:
    with pytest.raises(PackError):
        _prepare((replace(ROWS[0], increment_pct=cast(str, bad)), *ROWS[1:]))


def test_zone_duration_and_unavailable_combinations() -> None:
    with pytest.raises(PackError, match="zone"):
        validate_payload(_prepare(), expected_zone="inland", expected_duration_h=72)
    with pytest.raises(PackError):
        _prepare(zone="inland")
    with pytest.raises(PackError):
        _prepare(hours=72)
    with pytest.raises(PackError):
        prepare_series(
            ROWS,
            workbook_sha256="a" * 64,
            sheet="Fiction",
            source_zone="inland",
            expected_zone="inland",
            source_duration_h=96,
            expected_duration_h=96,
        )
    with pytest.raises(PackError):
        validate_payload(_prepare(), expected_zone="inland", expected_duration_h=96)


def test_refuse_normalisation_clock_errors_and_conflicting_cells() -> None:
    for rows in (
        ROWS[:-1],
        ROWS[::-1],
        (ROWS[0], replace(ROWS[1], hours_prior=9), ROWS[2]),
        (ROWS[0], replace(ROWS[1], increment_cell="C1"), ROWS[2]),
        (ROWS[0], replace(ROWS[1], cumulative_pct="1.10"), ROWS[2]),
        (*ROWS[:2], replace(ROWS[2], cumulative_pct="3.28")),
        tuple(replace(row, increment_pct="0.00", cumulative_pct="0.00") for row in ROWS),
        (
            replace(ROWS[0], increment_pct="50.00", cumulative_pct="50.00"),
            replace(ROWS[1], cumulative_pct="50.00"),
            replace(ROWS[2], increment_pct="50.00", cumulative_pct="99.99"),
        ),
    ):
        with pytest.raises(PackError):
            _prepare(rows)
    series = _prepare()
    series["intervals"][1]["width_s"] = 3600
    with pytest.raises(PackError):
        validate_payload(series, expected_zone="coastal", expected_duration_h=96)


def test_synthetic_transport_and_offline_readback(tmp_path: Path) -> None:
    stage = tmp_path / "stage"
    stage_synthetic(stage, "0.1.0-synthetic.1")
    manifest_path = stage / "manifest.json"
    manifest = parse_manifest(manifest_path.read_bytes())
    resource = manifest["resources"][0]
    resource.update(
        id="synthetic.preburst", schema=SCHEMA_ID, units="percent of burst", precision="0.01 percentage point"
    )
    payload = _prepare()
    source = tmp_path / "invented-cells.csv"
    source.write_bytes(b"9,1.11,1.11\n6,0.00,1.11\n3,2.22,3.32\n")
    payload["workbook_sha256"] = file_digest(source)["sha256"]
    manifest["sources"]["synthetic.samples"].update(
        original_name=source.name, sha256=payload["workbook_sha256"], title="Synthetic antecedent cells"
    )
    resource.update(locator="Invented rows 1 to 3, columns A to C", coverage="Synthetic Coastal 96 h control")
    resource["conversion"]["tool"] = "tools.preparation.gsam_preburst"
    evidence = resource["verification"]["evidence"]
    (stage / evidence).write_text("Three fictional antecedent intervals, total 3.33 percent.", encoding="utf-8")
    manifest["files"][evidence] = file_digest(stage / evidence)
    path = resource["path"]
    (stage / path).write_bytes(json_bytes(payload))
    manifest["files"][path] = file_digest(stage / path)
    manifest_path.write_bytes(json_bytes(manifest))
    archive, index = build_pack(stage, tmp_path / "release")
    root = install(index, archive, tmp_path / "data", TOOLKIT_VERSION)
    assert verify_installed(root, parse_index(index.read_bytes()), TOOLKIT_VERSION) == manifest
    assert (root / path).read_bytes() == json_bytes(payload)
    assert (
        validate_payload(read_json((root / path).read_bytes()), expected_zone="coastal", expected_duration_h=96)
        == payload
    )
