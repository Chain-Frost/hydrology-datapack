"""Structural validation of candidate GSAM exact-node payloads; no scientific admission."""

import argparse
import math
from pathlib import Path
from typing import Literal, TypedDict, cast

from jsonschema import Draft202012Validator, ValidationError, validate

from tools.contract import SCHEMAS, PackError, read_json, read_limited

SCHEMA_ID = "gsam.depth-area-v1"
Zone = Literal["coastal", "inland"]
Season = Literal["summer", "autumn", "winter", "spring"]


class DepthNode(TypedDict):
    """Represent a source season, duration, area and depth or unavailability."""

    season: Season
    duration_s: int
    area_km2: float
    depth_mm: float | None
    source_locator: str
    missing_reason: str | None


class DepthAreaPayload(TypedDict):
    """Group the exact GSAM depth-area nodes for a single zone."""

    zone: Zone
    policy_evidence: str
    nodes: list[DepthNode]


def _finite(value: float) -> float:
    try:
        result = float(value)
    except OverflowError as exc:
        raise PackError("GSAM values must be finite positive binary64 numbers") from exc
    if not math.isfinite(result) or result <= 0:
        raise PackError("GSAM values must be finite positive binary64 numbers")
    return result


def validate_payload(value: object) -> DepthAreaPayload:
    """Validate exact GSAM seasonal depth-area nodes.

    Parameters
    ----------
    value : object
        Decoded table for one zone with season, integer seconds, area in km² and depth in mm.

    Returns
    -------
    DepthAreaPayload
        The validated input with source nodes preserved.

    Raises
    ------
    PackError
        If the schema or numeric and axis checks fail.

    Notes
    -----
    The October 2006 workbook axes can extend beyond the independently qualified area.
    Validation preserves those nodes and missing depths. See docs/GSAM_PREPARATION.md.
    """
    schema = cast(dict[str, object], read_json((SCHEMAS / "payloads" / f"{SCHEMA_ID}.json").read_bytes()))
    try:
        validate(value, schema, cls=Draft202012Validator)
    except ValidationError as error:
        raise PackError(f"GSAM schema at {error.json_path}: {error.message}") from error
    payload = cast(DepthAreaPayload, value)
    seen: set[tuple[str, int, float]] = set()
    for node in payload["nodes"]:
        duration = node["duration_s"]
        if type(duration) is not int:
            raise PackError("GSAM duration must use an integer second token")
        area = _finite(node["area_km2"])
        depth = node["depth_mm"]
        if depth is not None:
            _finite(depth)
        key = (node["season"], duration, area)
        if key in seen:
            raise PackError("duplicate GSAM source node")
        seen.add(key)
    return payload


def main() -> None:
    """Run the gsam depth area command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="authorised local JSON or invented test data")
    args = parser.parse_args()
    payload = validate_payload(read_json(read_limited(cast(Path, args.payload), 16 * 1024**2)))
    print(f"Validated {len(payload['nodes'])} exact nodes for {payload['zone']}; not scientific admission")


if __name__ == "__main__":
    main()
