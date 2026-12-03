"""Synthetic source-node controls; no actual BoM depth samples."""

import copy
import math

import pytest

from tools.contract import PackError, json_bytes, read_json
from tools.preparation.gsam_depth_area import DepthAreaPayload, validate_payload


def fictional_payload() -> DepthAreaPayload:
    return {
        "zone": "coastal",
        "policy_evidence": "invented exact-node policy",
        "nodes": [
            {
                "season": "summer",
                "duration_s": 86400,
                "area_km2": 10,
                "depth_mm": 400,
                "source_locator": "invented A1",
                "missing_reason": None,
            },
            {
                "season": "autumn",
                "duration_s": 86400,
                "area_km2": 10,
                "depth_mm": None,
                "source_locator": "invented B1",
                "missing_reason": "invented unavailable",
            },
        ],
    }


def test_no_change_to_source_nodes_or_missing_values() -> None:
    payload = fictional_payload()
    before = copy.deepcopy(payload)
    assert validate_payload(payload) == before
    assert payload == before
    assert validate_payload(read_json(json_bytes(payload))) == before


def test_duplicate_nodes_refused() -> None:
    payload = fictional_payload()
    payload["nodes"].append(copy.deepcopy(payload["nodes"][0]))
    with pytest.raises(PackError, match="duplicate"):
        validate_payload(payload)


@pytest.mark.parametrize("bad", [True, math.nan, math.inf, 10**400, 0, -1])
def test_invalid_numeric_values(bad: float) -> None:
    payload = fictional_payload()
    payload["nodes"][0]["depth_mm"] = bad
    with pytest.raises(PackError):
        validate_payload(payload)
    payload = fictional_payload()
    payload["nodes"][0]["area_km2"] = bad
    with pytest.raises(PackError):
        validate_payload(payload)


def test_integer_duration_token_required() -> None:
    raw = read_json(json_bytes(fictional_payload()).replace(b'"duration_s": 86400,', b'"duration_s": 86400.0,', 1))
    with pytest.raises(PackError, match="integer second"):
        validate_payload(raw)


def test_missing_and_available_are_exclusive() -> None:
    payload = fictional_payload()
    payload["nodes"][0]["missing_reason"] = "invented"
    with pytest.raises(PackError, match="GSAM schema"):
        validate_payload(payload)
    payload = fictional_payload()
    payload["nodes"][1]["missing_reason"] = None
    with pytest.raises(PackError, match="GSAM schema"):
        validate_payload(payload)


def test_source_locator_is_mandatory() -> None:
    payload = fictional_payload()
    payload["nodes"][0]["source_locator"] = " "
    with pytest.raises(PackError, match="GSAM schema"):
        validate_payload(payload)
