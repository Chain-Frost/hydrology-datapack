"""Validate GTSMR depth-area preparation against the proposed Toolkit decoder."""

import argparse
import copy
import hashlib
import math
from pathlib import Path
from typing import Literal, TypedDict, cast

from jsonschema import Draft202012Validator, ValidationError, validate

from tools.contract import SCHEMAS, PackError, json_bytes, read_json, read_limited

SCHEMA_ID = "gtsmr.depth-area-v1"
TableKind = Literal["coastal-annual", "inland-annual", "swwa-winter"]
Interpolation = Literal["exact-only", "linear-area", "log-area"]
STANDARD_DURATIONS = (86400, 129600, 172800, 259200, 345600)


class AreaSample(TypedDict):
    """Store an area in km² and its source depth in mm or unavailability."""

    area_km2: float
    depth_mm: float | None
    missing_reason: str | None


class Curve(TypedDict):
    """Group area samples for a duration in seconds."""

    duration_s: int
    samples: list[AreaSample]


class DepthAreaPayload(TypedDict):
    """Represent a GTSMR table with its declared interpolation policy."""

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
    """Validate a GTSMR depth-area table.

    Parameters
    ----------
    value : object
        Decoded coastal annual, inland annual or SWWA winter table with depths in mm,
        areas in km² and durations in integer seconds.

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
    Tables require ordered curves for 24, 36, 48, 72 and 96 h. Coastal annual also
    requires 120 h. Unavailable samples remain explicit. This checks structure only.
    """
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


def prepare_log_area_payload(value: object, *, policy_evidence: str) -> DepthAreaPayload:
    """Prepare a new candidate from an exact-only table without changing its source samples."""
    original = validate_payload(value)
    if original["interpolation"] != "exact-only":
        raise PackError("Expected the retained exact-only GTSMR payload")
    candidate = copy.deepcopy(original)
    candidate["interpolation"] = "log-area"
    candidate["policy_evidence"] = policy_evidence
    return validate_payload(candidate)


def write_log_area_candidate(
    source: Path, output: Path, *, expected_sha256: str, policy_evidence: str
) -> tuple[str, str]:
    """Write a hash-bound GTSMR log-area candidate.

    Parameters
    ----------
    source : Path
        Retained exact-only JSON payload, up to 16 MiB.
    output : Path
        New output file to create exclusively.
    expected_sha256 : str
        Expected hexadecimal SHA-256 of the original payload.
    policy_evidence : str
        Reference for the interpolation policy decision.

    Returns
    -------
    tuple[str, str]
        SHA-256 digests of the original and candidate JSON, in that order.

    Raises
    ------
    PackError
        If identity or payload validation fails.
    FileExistsError
        If the output already exists.
    """
    original = read_limited(source, 16 * 1024**2)
    source_digest = hashlib.sha256(original).hexdigest()
    if source_digest != expected_sha256:
        raise PackError("Source payload SHA-256 does not match the expected identity")
    candidate = prepare_log_area_payload(read_json(original), policy_evidence=policy_evidence)
    encoded = json_bytes(candidate)
    # Revalidate the serialized candidate before writing; never alter the retained input.
    validate_payload(read_json(encoded))
    with output.open("xb") as stream:
        stream.write(encoded)
    return source_digest, hashlib.sha256(encoded).hexdigest()


def main() -> None:
    """Run the gtsmr depth area command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="authorised local JSON or invented test data")
    parser.add_argument("--log-area-output", type=Path, help="new candidate output; must not exist")
    parser.add_argument("--source-sha256", help="expected SHA-256 of the retained exact-only payload")
    parser.add_argument("--policy-evidence", help="explicit interpolation decision/evidence reference")
    args = parser.parse_args()
    path = cast(Path, args.payload)
    output = cast(Path | None, args.log_area_output)
    digest = cast(str | None, args.source_sha256)
    evidence = cast(str | None, args.policy_evidence)
    if output is not None:
        if digest is None or evidence is None:
            parser.error("--log-area-output requires --source-sha256 and --policy-evidence")
        old_digest, new_digest = write_log_area_candidate(
            path, output, expected_sha256=digest, policy_evidence=evidence
        )
        print(f"Source SHA-256: {old_digest}")
        print(f"Candidate SHA-256: {new_digest}")
        print("Candidate prepared; not installed, scientifically admitted, or published")
        return
    if digest is not None or evidence is not None:
        parser.error("--source-sha256 and --policy-evidence require --log-area-output")
    payload = validate_payload(read_json(read_limited(path, 16 * 1024**2)))
    print(f"Structurally valid: {SCHEMA_ID}, {payload['table_kind']}; not scientific admission")


if __name__ == "__main__":
    main()
