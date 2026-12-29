"""Prepare one historical GSAM antecedent series from independently verified cells.

The caller binds the source file, sheet and zone to the workbook inventory.
This module screens HRS6-compatible clocks. It does not admit source data.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypedDict, cast

from jsonschema import Draft202012Validator, ValidationError, validate

from tools.contract import SCHEMAS, PackError, read_json
from tools.preparation.gsam_depth_area import Zone

SCHEMA_ID = "gsam.preburst-v1"
_SCHEMA = cast(dict[str, object], read_json((SCHEMAS / "payloads" / f"{SCHEMA_ID}.json").read_bytes()))

# HRS6 (1999), Appendix B, intersected with ordinary 2006 GSAM durations.
# These are independent comparison clocks, not inferred workbook values.
_START_HOURS = {
    "coastal": {24: 33, 36: 27, 48: 21, 72: 15, 96: 9},
    "inland": {24: 21, 36: 18, 48: 15, 72: 6},
}


@dataclass(frozen=True, slots=True)
class SourceRow:
    """One row, oldest first. Percentages are verbatim fixed-point display tokens."""

    hours_prior: int
    increment_pct: str
    cumulative_pct: str
    hours_cell: str
    increment_cell: str
    cumulative_cell: str


class Interval(TypedDict):
    """Store a three-hour antecedent interval with percentages and cell references."""

    start_s: int
    width_s: int
    increment_pct: str
    cumulative_pct: str
    hours_cell: str
    increment_cell: str
    cumulative_cell: str


class Series(TypedDict):
    """Bind a historical antecedent series to its workbook, sheet and burst duration."""

    zone: Zone
    burst_duration_s: int
    workbook_sha256: str
    sheet: str
    intervals: list[Interval]


def _hundredths(token: str) -> int:
    # A strict token format keeps both the displayed digits and the rounding unit.
    if not re.fullmatch(r"(?:0|[1-9][0-9]?)\.[0-9]{2}", token):
        raise PackError("Expected a nonnegative percentage at verified hundredth precision")
    return int(token.replace(".", ""))


def cumulative_residuals(series: Series) -> tuple[int, ...]:
    """Return running sums minus reported totals in hundredths of a percentage point."""
    running = 0
    residuals: list[int] = []
    for row in series["intervals"]:
        running += _hundredths(row["increment_pct"])
        residuals.append(running - _hundredths(row["cumulative_pct"]))
    return tuple(residuals)


def validate_payload(value: object, *, expected_zone: Zone, expected_duration_h: int) -> Series:
    """Check prepared JSON against the requested zone, duration and source clock."""
    try:
        validate(value, _SCHEMA, cls=Draft202012Validator)
    except ValidationError as error:
        raise PackError(f"GSAM pre-burst schema at {error.json_path}: {error.message}") from error
    payload = cast(Series, value)
    if payload["zone"] != expected_zone or type(expected_duration_h) is not int:
        raise PackError("Unexpected GSAM pre-burst zone or duration")
    start = _START_HOURS[expected_zone].get(expected_duration_h)
    duration = payload["burst_duration_s"]
    if start is None or type(duration) is not int or duration != expected_duration_h * 3600:
        raise PackError("Unavailable or mismatched GSAM pre-burst duration")
    rows = payload["intervals"]
    if len(rows) != start // 3:
        raise PackError("Incomplete pre-burst clock")
    seen: set[str] = set()
    total = previous = 0
    lower = upper = 0
    for prior, row in zip(range(start, 0, -3), rows, strict=True):
        if type(row["start_s"]) is not int or row["start_s"] != -prior * 3600 or type(row["width_s"]) is not int:
            raise PackError("Expected three-hour intervals in order ending at burst start")
        for cell in (row["hours_cell"], row["increment_cell"], row["cumulative_cell"]):
            if cell in seen:
                raise PackError("Duplicate source cell")
            seen.add(cell)
        increment = _hundredths(row["increment_pct"])
        stated = _hundredths(row["cumulative_pct"])
        total += increment
        if stated < previous:
            raise PackError("Cumulative percentage decreases")
        # Propagate the possible true cumulative interval in half-hundredths.
        # Intersect it at every row with the independently rounded cumulative.
        lower = max(lower + max(0, 2 * increment - 1), 2 * stated - 1)
        upper = min(upper + 2 * increment + 1, 2 * stated + 1)
        if lower > upper:
            raise PackError("Cumulative percentage inconsistent with source rounding")
        previous = stated
    if not 0 < total < 10_000:
        raise PackError("Pre-burst total must be strictly between zero and 100 percent")
    return payload


def prepare_series(
    rows: Sequence[SourceRow],
    *,
    workbook_sha256: str,
    sheet: str,
    source_zone: Zone,
    source_duration_h: int,
    expected_zone: Zone,
    expected_duration_h: int,
) -> Series:
    """Prepare an October 2006 GSAM antecedent series.

    Parameters
    ----------
    rows : Sequence[SourceRow]
        Oldest-first three-hour source rows with fixed-point percentages and cell references.
    workbook_sha256 : str
        Hexadecimal SHA-256 of the source workbook.
    sheet : str
        Source sheet name.
    source_zone : Zone
        Zone identified by the source workbook.
    source_duration_h : int
        Associated burst duration in hours from the source.
    expected_zone : Zone
        Zone selected independently for verification.
    expected_duration_h : int
        Associated burst duration in hours selected for verification.

    Returns
    -------
    Series
        Intervals with signed start seconds relative to burst start, widths in seconds
        and original incremental and cumulative percentages of the associated burst depth.

    Raises
    ------
    PackError
        If source identity, clock, cell references or rounding consistency fail validation.

    Notes
    -----
    The HRS6 Appendix B clock screen admits Coastal 24–96 h and Inland 24–72 h at
    the discrete supported durations. The source sequence and percentages are preserved.
    """
    if type(source_duration_h) is not int or any(type(row.hours_prior) is not int for row in rows):
        raise PackError("Source hours must be integers")
    result: Series = {
        "zone": source_zone,
        "burst_duration_s": source_duration_h * 3600,
        "workbook_sha256": workbook_sha256,
        "sheet": sheet,
        "intervals": [
            {
                "start_s": -row.hours_prior * 3600,
                "width_s": 10800,
                "increment_pct": row.increment_pct,
                "cumulative_pct": row.cumulative_pct,
                "hours_cell": row.hours_cell,
                "increment_cell": row.increment_cell,
                "cumulative_cell": row.cumulative_cell,
            }
            for row in rows
        ],
    }
    return validate_payload(result, expected_zone=expected_zone, expected_duration_h=expected_duration_h)
