"""Validate the proposed GSDM DDA payload, without calculating PMP or admitting data."""

import argparse
from pathlib import Path
from typing import Literal, NotRequired, TypedDict, cast

from jsonschema import Draft202012Validator, ValidationError, validate

from tools.contract import SCHEMAS, PackError, read_json, read_limited
from tools.preparation._numeric import require_finite

SCHEMA_ID = "gsdm.dda-v1"
RESOURCE_ID = "gsdm.dda"
DURATIONS_MIN = (15, 30, 45, 60, 90, 120, 150, 180, 240, 300, 360)


class Sample(TypedDict):
    """Store a source log-area node with its depth or unavailability."""

    log10_area_km2: float
    depth_mm: float | None
    unavailable_reason: NotRequired[str]


Terrain = Literal["combined", "smooth", "rough"]


class Curve(TypedDict):
    """Store a GSDM duration and terrain curve with point depth and area nodes."""

    duration_minutes: int
    terrain: Terrain
    point_depth_mm: float
    samples: list[Sample]


class DdaPayload(TypedDict):
    """Represent a complete GSDM DDA candidate for structural validation."""

    schema: str
    curves: list[Curve]


def validate_payload(value: object) -> DdaPayload:
    """Validate a GSDM duration-depth-area payload.

    Parameters
    ----------
    value : object
        Decoded Figure 4 payload with durations in minutes, depths in mm and decimal
        logarithms of areas expressed in square kilometres.

    Returns
    -------
    DdaPayload
        The validated input with source nodes and explicit missing depths preserved.

    Raises
    ------
    PackError
        If the schema or numeric and axis checks fail.

    Notes
    -----
    The nominal axes span 1–1000 km² and 15–360 minutes. Only endpoint samples can
    be unavailable, and each curve must retain at least two available areal
    depths. Durations through 60 minutes have combined curves. Longer durations
    require separate smooth and rough curves.

    References
    ----------
    Bureau of Meteorology, June 2003, Generalised Short-Duration Method, Figure 4.
    See docs/REFERENCE_PREPARATION.md for the payload evidence requirements.

    Examples
    --------
    An invented payload retains an unavailable endpoint and its source reason.

    >>> samples = [
    ...     {"log10_area_km2": 0, "depth_mm": 41.0},
    ...     {"log10_area_km2": 1, "depth_mm": 30.0},
    ...     {"log10_area_km2": 3, "depth_mm": None, "unavailable_reason": "Invented gap"},
    ... ]
    >>> curves = [
    ...     {"duration_minutes": duration, "terrain": terrain, "point_depth_mm": 42.0, "samples": samples}
    ...     for duration in DURATIONS_MIN
    ...     for terrain in (("combined",) if duration <= 60 else ("smooth", "rough"))
    ... ]
    >>> checked = validate_payload({"schema": SCHEMA_ID, "curves": curves})
    >>> checked["curves"][0]["samples"][-1]["depth_mm"] is None
    True
    """
    schema = cast(dict[str, object], read_json((SCHEMAS / "payloads" / f"{SCHEMA_ID}.json").read_bytes()))
    try:
        validate(value, schema, cls=Draft202012Validator)
    except ValidationError as error:
        raise PackError(f"DDA schema at {error.json_path}: {error.message}") from error
    payload = cast(DdaPayload, value)
    groups: dict[int, set[Terrain]] = {}
    for curve in payload["curves"]:
        duration = curve["duration_minutes"]
        if type(duration) is not int:
            raise PackError("DDA duration must use an integer minute token")
        terrain = curve["terrain"]
        terrains = groups.setdefault(duration, set())
        if terrain in terrains:
            raise PackError(f"Duplicate DDA curve: {duration} min, {terrain}")
        terrains.add(terrain)
        require_finite(curve["point_depth_mm"], "DDA")
        samples = curve["samples"]
        coordinates = [sample["log10_area_km2"] for sample in samples]
        for coordinate in coordinates:
            require_finite(coordinate, "DDA")
        if coordinates[0] != 0 or coordinates[-1] != 3:
            raise PackError("DDA log-area axes must include the declared 1 and 1000 km² limits")
        if any(left >= right for left, right in zip(coordinates, coordinates[1:], strict=False)):
            raise PackError("DDA log-area coordinates must strictly increase")
        areas = [10**coordinate for coordinate in coordinates]
        if any(left >= right for left, right in zip(areas, areas[1:], strict=False)):
            raise PackError("DDA area nodes collapse in binary64")
        available = 0
        for index, sample in enumerate(samples):
            depth = sample["depth_mm"]
            if depth is None:
                if index not in (0, len(samples) - 1):
                    raise PackError("DDA unqualified interior samples are not supported by this proposal")
            else:
                require_finite(depth, "DDA")
                available += 1
        if available < 2:
            raise PackError("DDA curve must retain at least two available areal samples")
    if set(groups) != set(DURATIONS_MIN):
        raise PackError("Expected exactly the Figure 4 duration nodes")
    for duration, terrains in groups.items():
        expected = {"combined"} if duration <= 60 else {"smooth", "rough"}
        if terrains != expected:
            raise PackError(f"Incorrect terrain grouping for {duration} min")
    return payload


def main() -> None:
    """Run the gsdm dda command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="authorised local JSON or invented test data")
    args = parser.parse_args()
    path = cast(Path, args.payload)
    payload = validate_payload(read_json(read_limited(path, 16 * 1024**2)))
    print(f"Structurally valid: {SCHEMA_ID}, {len(payload['curves'])} curves; not scientific admission")


if __name__ == "__main__":
    main()
