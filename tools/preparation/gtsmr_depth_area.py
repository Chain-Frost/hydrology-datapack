"""Validate GTSMR depth-area preparation against the proposed Toolkit decoder."""

import argparse
import math
from pathlib import Path
from typing import Literal, TypedDict, cast

from jsonschema import Draft202012Validator, ValidationError, validate

from tools.contract import SCHEMAS, PackError, read_json, read_limited

SCHEMA_ID = "gtsmr.depth-area-v1"
TableKind = Literal["coastal-annual", "inland-annual", "swwa-winter"]
Interpolation = Literal["exact-only", "linear-area", "log-area"]
STANDARD_DURATIONS = (86400, 129600, 172800, 259200, 345600)


class AreaSample(TypedDict):
    area_km2: float
    depth_mm: float | None
    missing_reason: str | None


class Curve(TypedDict):
    duration_s: int
    samples: list[AreaSample]


class DepthAreaPayload(TypedDict):
    table_kind: TableKind
    interpolation: Interpolation
    policy_evidence: str
    curves: list[Curve]


def _finite(value: float) -> None:
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise PackError("GTSMR values must be finite binary64 numbers")


def validate_payload(value: object) -> DepthAreaPayload:
    """Match structural runtime constraints, not scientific admission."""
    schema = cast(dict[str, object], read_json((SCHEMAS / "payloads" / f"{SCHEMA_ID}.json").read_bytes()))
    try:
        validate(value, schema, cls=Draft202012Validator)
    except ValidationError as error:
        raise PackError(f"GTSMR schema at {error.json_path}: {error.message}") from error
    payload = cast(DepthAreaPayload, value)
    expected = (*STANDARD_DURATIONS, 432000) if payload["table_kind"] == "coastal-annual" else STANDARD_DURATIONS
    curves = payload["curves"]
    if any(type(curve["duration_s"]) is not int for curve in curves):
        raise PackError("GTSMR duration must use an integer second token")
    if tuple(curve["duration_s"] for curve in curves) != expected:
        raise PackError("GTSMR table must contain exactly its standard durations in ascending order")
    for curve in curves:
        samples = curve["samples"]
        areas = [sample["area_km2"] for sample in samples]
        for area in areas:
            _finite(area)
        if any(left >= right for left, right in zip(areas, areas[1:], strict=False)):
            raise PackError("GTSMR area axis must strictly increase")
        available = 0
        for sample in samples:
            depth = sample["depth_mm"]
            if depth is not None:
                _finite(depth)
                available += 1
        if not available:
            raise PackError("GTSMR curve has no available samples")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="authorised local JSON or invented test data")
    args = parser.parse_args()
    path = cast(Path, args.payload)
    payload = validate_payload(read_json(read_limited(path, 16 * 1024**2)))
    print(f"Structurally valid: {SCHEMA_ID}, {payload['table_kind']}; not scientific admission")


if __name__ == "__main__":
    main()
