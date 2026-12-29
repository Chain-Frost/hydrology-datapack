"""Synthetic GTSMR preparation checks. All source depths are invented."""

import copy
import hashlib
from pathlib import Path

import pytest

from tools.contract import PackError, json_bytes, read_json
from tools.preparation.gtsmr_depth_area import (
    DepthAreaPayload,
    TableKind,
    prepare_log_area_payload,
    validate_payload,
    write_log_area_candidate,
)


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


@pytest.mark.parametrize("kind", ["coastal-annual", "inland-annual", "swwa-winter"])
def test_log_area_candidate_preserves_all_source_nodes(kind: TableKind) -> None:
    original = fictional_payload(kind)
    original["curves"][0]["samples"][1].update(depth_mm=None, missing_reason="Invented gap")
    snapshot = copy.deepcopy(original)
    candidate = prepare_log_area_payload(original, policy_evidence="Invented decision")
    assert candidate == {**snapshot, "interpolation": "log-area", "policy_evidence": "Invented decision"}
    assert original == snapshot
    candidate["curves"][0]["samples"][0]["depth_mm"] = 123.0
    assert original == snapshot


def test_log_area_requires_valid_source_and_reference() -> None:
    original = fictional_payload()
    with pytest.raises(PackError, match="GTSMR schema"):
        prepare_log_area_payload(original, policy_evidence=" ")
    original["interpolation"] = "linear-area"
    with pytest.raises(PackError, match="exact-only"):
        prepare_log_area_payload(original, policy_evidence="Invented decision")


def test_log_area_file_preparation_is_pinned_and_non_overwriting(tmp_path: Path) -> None:
    original = fictional_payload("coastal-annual")
    source = tmp_path / "original.json"
    output = tmp_path / "candidate.json"
    original_bytes = json_bytes(original)
    source.write_bytes(original_bytes)
    digest = hashlib.sha256(original_bytes).hexdigest()
    with pytest.raises(PackError, match="SHA-256"):
        write_log_area_candidate(source, output, expected_sha256="0" * 64, policy_evidence="Invented")
    assert not output.exists()
    with pytest.raises(FileExistsError):
        write_log_area_candidate(source, source, expected_sha256=digest, policy_evidence="Invented")
    old, new = write_log_area_candidate(source, output, expected_sha256=digest, policy_evidence="Invented")
    encoded = output.read_bytes()
    assert old == digest
    assert new == hashlib.sha256(encoded).hexdigest()
    assert new != old
    assert read_json(encoded) == {**original, "interpolation": "log-area", "policy_evidence": "Invented"}
    with pytest.raises(FileExistsError):
        write_log_area_candidate(source, output, expected_sha256=digest, policy_evidence="Other")
    assert source.read_bytes() == original_bytes
    assert output.read_bytes() == encoded


def test_cli_requires_complete_interpolation_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import sys

    from tools.preparation.gtsmr_depth_area import main

    source, output = tmp_path / "exact.json", tmp_path / "candidate.json"
    source.write_bytes(json_bytes(fictional_payload()))
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    command = ["gtsmr_depth_area", str(source)]
    target = ["--log-area-output", str(output)]
    evidence = ["--source-sha256", digest, "--policy-evidence", "Synthetic decision"]
    monkeypatch.setattr(sys, "argv", command)
    main()
    assert "inland-annual" in capsys.readouterr().out
    for incomplete in (target, evidence, target + evidence[:2], target + evidence[2:]):
        monkeypatch.setattr(sys, "argv", command + incomplete)
        with pytest.raises(SystemExit) as error:
            main()
        assert error.value.code == 2
        assert not output.exists()
    monkeypatch.setattr(sys, "argv", command + target + evidence)
    main()
    summary = capsys.readouterr().out
    assert digest in summary and hashlib.sha256(output.read_bytes()).hexdigest() in summary
    assert validate_payload(read_json(output.read_bytes()))["interpolation"] == "log-area"
