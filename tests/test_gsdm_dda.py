"""Synthetic payload tests; all depths are invented and not BoM reference data."""

import copy
import sys
from pathlib import Path

import pytest

from tools.contract import PackError, json_bytes, read_json
from tools.preparation.gsdm_dda import DdaPayload, Terrain, main, validate_payload


def fictional_payload() -> DdaPayload:
    payload: DdaPayload = {"schema": "gsdm.dda-v1", "curves": []}
    # Official duration keys; all numerical depths are invented.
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


def test_nonstandard_duration_rejected_even_with_correct_group_count() -> None:
    payload = fictional_payload()
    payload["curves"][0]["duration_minutes"] = 20
    with pytest.raises(PackError, match="DDA schema"):
        validate_payload(payload)


def test_duration_requires_integer_wire_token() -> None:
    payload = fictional_payload()
    # JSON Schema treats integral floats as integers; the semantic check must refuse.
    raw = read_json(json_bytes(payload).replace(b'"duration_minutes": 15,', b'"duration_minutes": 15.0,', 1))
    with pytest.raises(PackError, match="integer minute token"):
        validate_payload(raw)


def test_collapsed_ordinary_area_axis_refused() -> None:
    payload = fictional_payload()
    payload["curves"][0]["samples"][1]["log10_area_km2"] = 1e-20
    with pytest.raises(PackError, match="collapse"):
        validate_payload(payload)


def test_two_unqualified_endpoints_leave_too_few_depth_samples() -> None:
    payload = fictional_payload()
    samples = payload["curves"][0]["samples"]
    for index in (0, -1):
        samples[index]["depth_mm"] = None
        samples[index]["unavailable_reason"] = "Invented missing endpoint"
    with pytest.raises(PackError, match="at least two available"):
        validate_payload(payload)


def test_cli_checks_complete_duration_inventory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    payload = fictional_payload()
    source = tmp_path / "dda.json"
    source.write_bytes(json_bytes(payload))
    monkeypatch.setattr(sys, "argv", ["gsdm_dda", str(source)])
    main()
    assert "gsdm.dda-v1, 18 curves" in capsys.readouterr().out

    payload["curves"] = [curve for curve in payload["curves"] if curve["duration_minutes"] != 360]
    source.write_bytes(json_bytes(payload))
    with pytest.raises(PackError, match=r"DDA schema at \$.curves"):
        main()
