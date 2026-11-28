"""Synthetic payload tests; all depths are invented and not BoM reference data."""

import copy

import pytest

from tools.contract import PackError, read_json
from tools.preparation.gsdm_dda import DdaPayload, Terrain, validate_payload


def fictional_payload() -> DdaPayload:
    payload: DdaPayload = {"schema": "gsdm.dda-v1", "curves": []}
    # Only the number of source series and terrain grouping are under contract.
    for duration in (15, 30, 45, 60, 90, 120, 150, 180, 240, 300, 360):
        terrains: tuple[Terrain, ...] = ("combined",) if duration <= 60 else ("smooth", "rough")
        for terrain in terrains:
            payload["curves"].append(
                {
                    "duration_minutes": duration,
                    "terrain": terrain,
                    "point_depth_mm": 42.0,
                    "samples": [
                        {"log10_area_km2": 0, "depth_mm": 41.0},
                        {"log10_area_km2": 1.5, "depth_mm": 30.0},
                        {"log10_area_km2": 3, "depth_mm": 10.0},
                    ],
                }
            )
    return payload


def test_valid_invented_payload() -> None:
    payload = fictional_payload()
    assert validate_payload(payload) == payload


def test_unqualified_endpoint_retained_without_numeric_depth() -> None:
    payload = fictional_payload()
    payload["curves"][-1]["samples"][-1] = {
        "log10_area_km2": 3,
        "depth_mm": None,
        "unavailable_reason": "Invented missing source endpoint",
    }
    assert validate_payload(payload) == payload


def test_duplicate_curve_rejected() -> None:
    payload = fictional_payload()
    payload["curves"][-1] = copy.deepcopy(payload["curves"][0])
    with pytest.raises(PackError, match="Duplicate"):
        validate_payload(payload)


def test_invalid_terrain_group_rejected() -> None:
    payload = fictional_payload()
    payload["curves"][0]["terrain"] = "smooth"
    with pytest.raises(PackError, match="terrain grouping"):
        validate_payload(payload)


def test_axis_order_and_extent() -> None:
    payload = fictional_payload()
    samples = payload["curves"][0]["samples"]
    samples[1]["log10_area_km2"] = 0
    with pytest.raises(PackError, match="strictly increase"):
        validate_payload(payload)
    samples[1]["log10_area_km2"] = 1.5
    samples[-1]["log10_area_km2"] = 2.5
    with pytest.raises(PackError, match="limits"):
        validate_payload(payload)


def test_missing_value_requires_reason_and_cannot_be_interior() -> None:
    payload = fictional_payload()
    samples = payload["curves"][0]["samples"]
    samples[-1]["depth_mm"] = None
    with pytest.raises(PackError, match="DDA schema"):
        validate_payload(payload)
    samples[-1]["unavailable_reason"] = "Invented"
    samples[1]["depth_mm"] = None
    samples[1]["unavailable_reason"] = "Invented"
    with pytest.raises(PackError, match="interior"):
        validate_payload(payload)


@pytest.mark.parametrize("depth", [float("inf"), float("nan"), 10**400, -1.0, 0.0, True])
def test_invalid_numeric_depth_refused(depth: float) -> None:
    payload = fictional_payload()
    payload["curves"][0]["point_depth_mm"] = depth
    with pytest.raises(PackError):
        validate_payload(payload)


def test_json_rejects_duplicate_fields() -> None:
    with pytest.raises(PackError, match="Duplicate JSON key"):
        validate_payload(read_json(b'{"schema":"gsdm.dda-v1","schema":"bad","curves":[]}'))


def test_schema_mismatch_refused() -> None:
    payload = fictional_payload()
    payload["schema"] = "gsdm.dda-v2"
    with pytest.raises(PackError, match="DDA schema"):
        validate_payload(payload)
