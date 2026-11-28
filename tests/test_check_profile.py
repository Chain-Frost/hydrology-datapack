"""Initial profile preflight on invented data, not publisher resources."""

import copy
from pathlib import Path
from typing import cast

import pytest

from tools.contract import PackError, file_digest, json_bytes, read_json
from tools.preparation.check_profile import check_profile
from tools.verification.demo_pack import stage_synthetic

VERSION = "0.1.0-synthetic.1"


def write_manifest(staged: Path, manifest: dict[str, object]) -> None:
    (staged / "manifest.json").write_bytes(json_bytes(manifest))


def make_profile(staged: Path) -> dict[str, object]:
    stage_synthetic(staged, VERSION)
    manifest = cast(dict[str, object], read_json((staged / "manifest.json").read_bytes()))
    base = cast(list[dict[str, object]], manifest["resources"])[0]
    files = cast(dict[str, object], manifest["files"])
    del files["resources/signal.json"]
    (staged / "resources/signal.json").unlink()
    resources: list[dict[str, object]] = []
    for kind in ("coastal-annual", "inland-annual", "swwa-winter"):
        durations = [86400, 129600, 172800, 259200, 345600]
        if kind == "coastal-annual":
            durations.append(432000)
        path = f"resources/gtsmr_{kind.replace('-', '_')}.json"
        payload = {
            "table_kind": kind,
            "interpolation": "exact-only",
            "policy_evidence": "Invented test",
            "curves": [
                {
                    "duration_s": duration,
                    "samples": [
                        {"area_km2": 1, "depth_mm": 11, "missing_reason": None},
                        {"area_km2": 10, "depth_mm": 10, "missing_reason": None},
                    ],
                }
                for duration in durations
            ],
        }
        (staged / path).write_bytes(json_bytes(payload))
        files[path] = file_digest(staged / path)
        resource = copy.deepcopy(base)
        resource.update(
            id=f"gtsmr.depth-area.{kind}",
            schema="gtsmr.depth-area-v1",
            path=path,
            units="mm",
        )
        resources.append(resource)
    manifest["profile"] = "gtsmr"
    manifest["resources"] = resources
    write_manifest(staged, manifest)
    return manifest


def test_preflight_matching_profile(tmp_path: Path) -> None:
    make_profile(tmp_path)
    result = check_profile(tmp_path)
    assert result["profile"] == "gtsmr"
    assert len(result["resources"]) == 3


def test_preflight_rejects_metadata_mismatch(tmp_path: Path) -> None:
    manifest = make_profile(tmp_path)
    resources = cast(list[dict[str, object]], manifest["resources"])
    resources[0]["units"] = "inches"
    write_manifest(tmp_path, manifest)
    with pytest.raises(PackError, match="metadata differs"):
        check_profile(tmp_path)


def test_preflight_rejects_changed_payload_bytes(tmp_path: Path) -> None:
    make_profile(tmp_path)
    path = tmp_path / "resources/gtsmr_inland_annual.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(PackError, match="exceeds|does not match"):
        check_profile(tmp_path)


def test_preflight_rejects_swapped_table_kind_even_with_valid_digest(tmp_path: Path) -> None:
    manifest = make_profile(tmp_path)
    name = "resources/gtsmr_inland_annual.json"
    (tmp_path / name).write_bytes((tmp_path / "resources/gtsmr_swwa_winter.json").read_bytes())
    files = cast(dict[str, object], manifest["files"])
    files[name] = file_digest(tmp_path / name)
    write_manifest(tmp_path, manifest)
    with pytest.raises(PackError, match="table kind"):
        check_profile(tmp_path)


def test_preflight_rejects_incomplete_profile(tmp_path: Path) -> None:
    manifest = make_profile(tmp_path)
    resources = cast(list[dict[str, object]], manifest["resources"])
    missing = cast(str, resources.pop()["path"])
    files = cast(dict[str, object], manifest["files"])
    del files[missing]
    write_manifest(tmp_path, manifest)
    with pytest.raises(PackError, match="membership"):
        check_profile(tmp_path)
