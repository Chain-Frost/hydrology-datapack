"""Synthetic GTSMR preparation checks. All source depths are invented."""

import copy

import pytest

from tools.contract import PackError, json_bytes, read_json
from tools.preparation.gtsmr_depth_area import DepthAreaPayload, TableKind, validate_payload


def fictional_payload(kind: TableKind = "inland-annual") -> DepthAreaPayload:
    durations: tuple[int, ...] = (86400, 129600, 172800, 259200, 345600)
    if kind == "coastal-annual":
        durations = (*durations, 432000)
    return {
        "table_kind": kind,
        "interpolation": "exact-only",
        "policy_evidence": "Invented reference",
        "curves": [
            {
                "duration_s": duration,
                "samples": [
                    {"area_km2": 1, "depth_mm": 20.0, "missing_reason": None},
                    {"area_km2": 10, "depth_mm": 10.0, "missing_reason": None},
                    {"area_km2": 100, "depth_mm": 11.0, "missing_reason": None},
                ],
            }
            for duration in durations
        ],
    }


@pytest.mark.parametrize("kind", ["coastal-annual", "inland-annual", "swwa-winter"])
def test_source_increase_is_preserved(kind: TableKind) -> None:
    payload = fictional_payload(kind)
    assert validate_payload(payload) == payload
    assert payload["curves"][0]["samples"][2]["depth_mm"] == 11.0


def test_explicit_missing_sample_retained() -> None:
    payload = fictional_payload()
    sample = payload["curves"][0]["samples"][1]
    sample["depth_mm"] = None
    sample["missing_reason"] = "Invented unavailable source value"
    assert validate_payload(payload) == payload


def test_missing_reason_and_available_depth_exclusive() -> None:
    payload = fictional_payload()
    sample = payload["curves"][0]["samples"][1]
    sample["missing_reason"] = "Invented"
    with pytest.raises(PackError, match="GTSMR schema"):
        validate_payload(payload)
    sample["depth_mm"] = None
    sample["missing_reason"] = None
    with pytest.raises(PackError, match="GTSMR schema"):
        validate_payload(payload)


def test_all_missing_curve_refused() -> None:
    payload = fictional_payload()
    for sample in payload["curves"][0]["samples"]:
        sample["depth_mm"] = None
        sample["missing_reason"] = "Invented"
    with pytest.raises(PackError, match="no available"):
        validate_payload(payload)


def test_exact_duration_order_required() -> None:
    payload = fictional_payload()
    payload["curves"][1] = copy.deepcopy(payload["curves"][0])
    with pytest.raises(PackError, match="standard durations"):
        validate_payload(payload)
    payload = fictional_payload("coastal-annual")
    payload["curves"].pop()
    with pytest.raises(PackError, match="GTSMR schema"):
        validate_payload(payload)


def test_integer_wire_token_required() -> None:
    raw = read_json(json_bytes(fictional_payload()).replace(b'"duration_s": 86400,', b'"duration_s": 86400.0,', 1))
    with pytest.raises(PackError, match="integer second token"):
        validate_payload(raw)


def test_bad_area_axis() -> None:
    payload = fictional_payload()
    payload["curves"][0]["samples"][1]["area_km2"] = 1
    with pytest.raises(PackError, match="strictly increase"):
        validate_payload(payload)


@pytest.mark.parametrize("depth", [float("inf"), float("nan"), 10**400, -1.0, 0.0, True])
def test_invalid_depth_refused(depth: float) -> None:
    payload = fictional_payload()
    payload["curves"][0]["samples"][1]["depth_mm"] = depth
    with pytest.raises(PackError):
        validate_payload(payload)


def test_interpolation_policy_needs_evidence() -> None:
    payload = fictional_payload()
    payload["interpolation"] = "log-area"
    assert validate_payload(payload) == payload
    payload["policy_evidence"] = "  "
    with pytest.raises(PackError, match="GTSMR schema"):
        validate_payload(payload)
