"""Offline extraction and review of the October 2006 GSAM pre-burst profile."""

import hashlib
from dataclasses import dataclass
from importlib import import_module
from math import isfinite
from pathlib import Path
from typing import Any

from tools.contract import (
    MANIFEST_NAME,
    MAX_MANIFEST,
    Manifest,
    PackError,
    file_digest,
    json_bytes,
    parse_manifest,
    read_limited,
    require_regular,
)
from tools.preparation.gsam_depth_area import Zone
from tools.preparation.gsam_preburst import SCHEMA_ID, Series, SourceRow, prepare_series
from tools.preparation.source_notices import verify_notice_index

PROFILE = "bom-gsam-preburst"
# One-based heading rows. Each block includes a heading, column labels, a
# zero origin, the HRS6 intervals, and (except at EOF) a blank separator.
_HEADINGS: dict[Zone, dict[int, int]] = {
    "coastal": {24: 19, 36: 34, 48: 47, 72: 58, 96: 67},
    "inland": {24: 14, 36: 25, 48: 35, 72: 44},
}
_LAST = {"coastal": 72, "inland": 48}


@dataclass(frozen=True, slots=True)
class Block:
    """Retain the source zero row alongside its prepared GSAM interval series.

    Attributes
    ----------
    origin : SourceRow
        Separate source zero row, with time in hours before the burst and percentages of burst depth.
    series : Series
        Prepared interval rows in source order, retaining source cell references and percentages.
    """

    origin: SourceRow
    series: Series

    @property
    def locator(self) -> str:
        """Identify the source extent of the extracted block.

        Returns
        -------
        str
            An Excel range on Sheet1 from the zero-origin time cell to the final cumulative percentage cell.
        """
        return f"Sheet1!{self.origin.hours_cell}:{self.series['intervals'][-1]['cumulative_cell']}"


def _row(book: Any, sheet: Any, line: int) -> SourceRow:
    values: list[float] = []
    for col, expected_format in enumerate(("General", "0.00", "0.00")):
        cell = sheet.cell(line - 1, col)
        fmt = book.format_map[book.xf_list[cell.xf_index].format_key].format_str
        if cell.ctype != 2 or fmt != expected_format or not isfinite(cell.value):
            raise PackError(f"Unexpected numeric cell or format on row {line}")
        values.append(cell.value)
    hours, increment, cumulative = values
    if not hours.is_integer() or any(float(f"{p:.2f}") != p for p in (increment, cumulative)):
        raise PackError(f"Hidden precision on row {line}")
    return SourceRow(int(hours), f"{increment:.2f}", f"{cumulative:.2f}", f"A{line}", f"B{line}", f"C{line}")


def extract_workbook(data: bytes, *, zone: Zone, expected_sha256: str) -> dict[str, Block]:
    """Extract source rows from a pinned October 2006 GSAM workbook.

    Parameters
    ----------
    data : bytes
        Original independently checked, formula-free BIFF8 workbook bytes.
    zone : Zone
        Coastal or Inland workbook identity.
    expected_sha256 : str
        Expected hexadecimal SHA-256 of the workbook.

    Returns
    -------
    dict[str, Block]
        Workbook blocks keyed by resource ID, including separate evidence for the zero row.

    Notes
    -----
    See docs/GSAM_PREPARATION.md for the workbook inventory and reviewed sheet ranges.
    """
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise PackError("Workbook differs from reviewed SHA-256")
    book = import_module("xlrd").open_workbook(file_contents=data, formatting_info=True)
    if book.biff_version != 80 or book.sheet_names() != ["Sheet1", "Sheet2", "Sheet3"]:
        raise PackError("Unexpected workbook layout")
    sheet = book.sheet_by_index(0)
    if (
        zone not in _HEADINGS
        or sheet.nrows < _LAST[zone]
        or sheet.ncols < 3
        or str(sheet.cell_value(0, 0)).split() != [zone.upper(), "PRE-BURST", "ALL", "AREAS"]
        or any(s.nrows for s in book.sheets()[1:])
    ):
        raise PackError("Unexpected worksheet or zone")
    for line in range(sheet.nrows):
        if any(value != "" for value in sheet.row_values(line)[3 if line < _LAST[zone] else 0 :]):
            raise PackError("Unexpected data outside the worksheet tables")

    blocks: dict[str, Block] = {}
    headings = list(_HEADINGS[zone].items())
    for i, (duration, heading) in enumerate(headings):
        if sheet.row_values(heading - 1)[:3] != [f"{duration}HOURS", "", ""] or sheet.row_values(heading)[:3] != [
            "Hours_Prior",
            "Incremental_%",
            "Cumulative_%",
        ]:
            raise PackError("Unexpected duration or column headings")
        end = _LAST[zone]
        if i + 1 < len(headings):
            end = headings[i + 1][1] - 2
            if sheet.row_values(end)[:3] != ["", "", ""]:
                raise PackError("Expected a blank table separator")
        origin = _row(book, sheet, heading + 2)
        rows = [_row(book, sheet, n) for n in range(heading + 3, end + 1)]
        if (origin.hours_prior, origin.increment_pct, origin.cumulative_pct) != (
            rows[0].hours_prior + 3,
            "0.00",
            "0.00",
        ):
            raise PackError("Invalid pre-burst zero origin")
        series = prepare_series(
            rows,
            workbook_sha256=expected_sha256,
            sheet=sheet.name,
            source_zone=zone,
            source_duration_h=duration,
            expected_zone=zone,
            expected_duration_h=duration,
        )
        blocks[f"gsam.preburst.{zone}.{duration}h"] = Block(origin, series)
    return blocks


def verify_profile(staged: Path, *, coastal: bytes, inland: bytes) -> Manifest:
    """Replay reviewed GSAM pre-burst staging against both original workbooks.

    Parameters
    ----------
    staged : Path
        Directory containing the authorised-local profile manifest, resources and notices.
    coastal : bytes
        Original October 2006 Coastal workbook bytes.
    inland : bytes
        Original October 2006 Inland workbook bytes.

    Returns
    -------
    Manifest
        Parsed manifest after profile metadata, source digests, resource bytes and notices are checked.

    Raises
    ------
    PackError
        If the source workbooks, profile metadata, prepared resources or notices disagree.
    ImportError
        If the optional preparation dependency xlrd is unavailable.
    OSError
        If a required local file cannot be read.

    Notes
    -----
    The replay checks the original hour, incremental and cumulative percentage
    columns, worksheet locators and the declared 0.01 percentage point precision.
    The checked values represent percentages of the burst depth for each
    source duration.

    References
    ----------
    October 2006 BoM GSAM pre-burst workbooks, Sheet1. See docs/GSAM_PREPARATION.md
    for the reviewed source inventory and worksheet ranges.
    """
    require_regular(staged, directory=True)
    require_regular(staged / MANIFEST_NAME)
    require_regular(staged / "resources", directory=True)
    manifest = parse_manifest(read_limited(staged / MANIFEST_NAME, MAX_MANIFEST))
    if manifest["profile"] != PROFILE or manifest["distribution"] != "authorised-local":
        raise PackError("Expected the private GSAM pre-burst profile")
    items = {item["id"]: item for item in manifest["resources"]}
    if set(manifest["sources"]) != {f"gsam.preburst.{zone}" for zone in _HEADINGS}:
        raise PackError("Expected both GSAM pre-burst source records")
    for zone in _HEADINGS:
        source = f"gsam.preburst.{zone}"
        record = manifest["sources"][source]
        if record["original_name"] != f"pre_burst_{zone}.xls":
            raise PackError("Unexpected GSAM pre-burst source name")
        data = coastal if zone == "coastal" else inland
        for key, block in extract_workbook(data, zone=zone, expected_sha256=record["sha256"]).items():
            item = items.pop(key, None)
            if (
                item is None
                or item["source_ids"] != [source]
                or item["schema"] != SCHEMA_ID
                or item["version"] != "1.0.0"
                or item["units"] != "percent of burst"
                or item["interpolation"] != "none"
                or item["conversion"]["method"] != "lossless-conversion"
                or item["precision"] != "0.01 percentage points"
                or item["locator"] != block.locator
                or item["path"] != f"resources/{key}.json"
                or file_digest(staged / item["path"]) != manifest["files"][item["path"]]
                or read_limited(staged / item["path"], 1024 * 1024) != json_bytes(block.series)
            ):
                raise PackError(f"Missing or inconsistent pre-burst resource: {key}")
    if items:
        raise PackError("Unexpected pre-burst resources")
    verify_notice_index(staged, manifest)
    return manifest
