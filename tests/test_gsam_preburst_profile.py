"""Synthetic BIFF8 reader controls, with no original data or derived rainfall."""

import hashlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from tools.contract import PackError, file_digest, json_bytes, parse_manifest
from tools.preparation.gsam_depth_area import Zone
from tools.preparation.gsam_preburst_profile import PROFILE, extract_workbook, verify_profile
from tools.verification.demo_pack import stage_synthetic

_HEADERS = ("Hours_Prior", "Incremental_%", "Cumulative_%")


def _sheet(zone: Zone) -> list[list[object]]:
    counts = (11, 9, 7, 5, 3) if zone == "coastal" else (7, 6, 5, 2)
    rows: list[list[object]] = [[f"{zone.upper()} PRE-BURST ALL AREAS", "", ""]]
    rows.extend([["", "", ""] for _ in range(17 if zone == "coastal" else 12)])
    for duration, count in zip([24, 36, 48, 72, 96][: len(counts)], counts, strict=True):
        rows.extend([[f"{duration}HOURS", "", ""], list(_HEADERS), [float((count + 1) * 3), 0.0, 0.0]])
        rows.extend([[float((count - i) * 3), 0.5, (i + 1) / 2] for i in range(count)])
        rows.append(["", "", ""])
    return rows[:-1]


def _book(rows: list[list[object]]) -> Mock:
    sheet = Mock(nrows=len(rows), ncols=3)
    sheet.name = "Sheet1"

    def value(i: int, j: int) -> object:
        return rows[i][j]

    def cell(i: int, j: int) -> SimpleNamespace:
        return SimpleNamespace(ctype=2, value=rows[i][j], xf_index=int(j > 0))

    sheet.cell_value.side_effect = value
    sheet.row_values.side_effect = rows.__getitem__
    sheet.cell.side_effect = cell
    book = Mock(biff_version=80)
    book.sheet_names.return_value = ["Sheet1", "Sheet2", "Sheet3"]
    book.sheet_by_index.return_value = sheet
    book.sheets.return_value = [sheet, Mock(nrows=0), Mock(nrows=0)]
    book.xf_list = [SimpleNamespace(format_key=k) for k in ("General", "0.00")]
    book.format_map = {k: SimpleNamespace(format_str=k) for k in ("General", "0.00")}
    return book


@pytest.mark.parametrize(
    ("row", "column", "value", "error"),
    [
        (1, 0, "INLAND PRE-BURST ALL AREAS", "zone"),
        (19, 0, "12HOURS", "duration"),
        (20, 1, "Cumulative_%", "column"),
        (21, 0, 33.0, "origin"),
        (21, 1, 0.1, "origin"),
        (22, 0, 32.9, "precision"),
        (23, 1, 0.50001, "precision"),
        (32, 2, float("inf"), "numeric"),
        (33, 0, 0.0, "separator"),
    ],
)
def test_reject_changed_source(row: int, column: int, value: object, error: str) -> None:
    rows = _sheet("coastal")
    rows[row - 1][column] = value
    with patch("xlrd.open_workbook", return_value=_book(rows)), pytest.raises(PackError, match=error):
        extract_workbook(b"test", zone="coastal", expected_sha256=hashlib.sha256(b"test").hexdigest())


def test_digest_before_parse_and_format_before_conversion() -> None:
    with pytest.raises(PackError, match="SHA-256"):
        extract_workbook(b"invalid", zone="coastal", expected_sha256="0" * 64)
    book = _book(_sheet("inland"))
    book.format_map["0.00"].format_str = "0.00%"
    with patch("xlrd.open_workbook", return_value=book), pytest.raises(PackError, match="format"):
        extract_workbook(b"test", zone="inland", expected_sha256=hashlib.sha256(b"test").hexdigest())


def test_private_profile_replay(tmp_path: Path) -> None:
    stage_synthetic(tmp_path, "1.0.0-synthetic.1")
    path = tmp_path / "manifest.json"
    m = parse_manifest(path.read_bytes())
    m.update(profile=PROFILE, distribution="authorised-local", pack_version="1.3.0-local.1", toolkit_versions=["0.1.1"])
    source = m["sources"].pop("synthetic.samples")
    item = m["resources"].pop()
    item["rights"]["status"] = "authorised-local"
    item["verification"]["status"] = "independently-verified"
    item["conversion"]["method"] = "lossless-conversion"
    del m["files"][item["path"]]
    zones: tuple[Zone, ...] = ("coastal", "inland")
    for zone in zones:
        sha = hashlib.sha256(zone.encode()).hexdigest()
        sid = f"gsam.preburst.{zone}"
        m["sources"][sid] = {**source, "sha256": sha, "original_name": f"pre_burst_{zone}.xls"}
        with patch("xlrd.open_workbook", return_value=_book(_sheet(zone))):
            blocks = extract_workbook(zone.encode(), zone=zone, expected_sha256=sha)
        for key, b in blocks.items():
            name = f"resources/{key}.json"
            (tmp_path / name).write_bytes(json_bytes(b.series))
            m["files"][name] = file_digest(tmp_path / name)
            m["resources"].append(
                {
                    **item,
                    "id": key,
                    "path": name,
                    "schema": "gsam.preburst-v1",
                    "version": "1.0.0",
                    "units": "percent of burst",
                    "source_ids": [sid],
                    "locator": b.locator,
                    "precision": "0.01 percentage points",
                }
            )
            assert b.origin.hours_prior * 3600 == 10800 - b.series["intervals"][0]["start_s"]
            assert all(row["increment_pct"] == "0.50" for row in b.series["intervals"])
    assert len(m["resources"]) == 9
    assert m["resources"][0]["locator"] == "Sheet1!A21:C32"
    assert m["resources"][-1]["locator"] == "Sheet1!A46:C48"
    path.write_bytes(json_bytes(m))

    def replay() -> None:
        with (
            patch("xlrd.open_workbook", side_effect=[_book(_sheet(zone)) for zone in zones]),
            patch("tools.preparation.gsam_preburst_profile.verify_notice_index"),
        ):
            verify_profile(tmp_path, coastal=b"coastal", inland=b"inland")

    replay()
    swapped = m["resources"][0]
    swapped["source_ids"] = ["gsam.preburst.inland"]
    path.write_bytes(json_bytes(m))
    with pytest.raises(PackError, match="inconsistent"):
        replay()
    swapped["source_ids"] = ["gsam.preburst.coastal"]
    payload = tmp_path / swapped["path"]
    payload.write_bytes(payload.read_bytes().replace(b"0.50", b"0.51"))
    m["files"][swapped["path"]] = file_digest(payload)
    path.write_bytes(json_bytes(m))
    with pytest.raises(PackError, match="inconsistent"):
        replay()
