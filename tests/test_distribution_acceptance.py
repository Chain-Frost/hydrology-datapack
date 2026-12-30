"""Reviewed inventory and reproducible multi-profile checks with fictional data."""

import os
import subprocess
from pathlib import Path
from typing import cast
from unittest.mock import Mock
from zipfile import ZipFile

import pytest
from packaging.utils import parse_wheel_filename

from tools.contract import Manifest, PackError, file_digest, json_bytes, parse_manifest, read_json
from tools.preparation.source_notices import render_notice_index
from tools.verification import distribution_acceptance as acceptance
from tools.verification.demo_pack import stage_synthetic
from tools.verification.distribution_acceptance import (
    Inventory,
    ProfilePin,
    ProfileReceipt,
    accept_distribution,
    build_profiles,
    check_observed_inventory,
    read_inventory,
    verify_selection,
)


def stage_profile(directory: Path, profile: str, identifier: str) -> Manifest:
    stage_synthetic(directory, "0.1.0-synthetic.1")
    path = directory / "manifest.json"
    manifest = parse_manifest(path.read_bytes())
    manifest["profile"] = profile
    resource = manifest["resources"][0]
    resource["id"] = identifier
    evidence = directory / resource["verification"]["evidence"]
    evidence.write_text(
        f"## Transformation: {identifier}\n\n"
        "- Preparation steps: Read invented CSV and write JSON.\n"
        "- Value treatment: unchanged\n"
        "- Values and precision: Integers copied exactly; no rounding.\n"
        "- Structure and metadata: Columns represented as arrays.\n"
        "- Preserved: Source values and row order.\n",
        encoding="utf-8",
    )
    manifest["files"][resource["verification"]["evidence"]] = file_digest(evidence)
    notice = directory / "THIRD_PARTY_NOTICES.md"
    notice.write_bytes(render_notice_index(directory, manifest))
    manifest["files"]["THIRD_PARTY_NOTICES.md"] = file_digest(notice)
    path.write_bytes(json_bytes(manifest))
    return parse_manifest(path.read_bytes())


def inventory_for(directories: list[Path]) -> Inventory:
    profiles: dict[str, ProfilePin] = {}
    for directory in directories:
        manifest = parse_manifest((directory / "manifest.json").read_bytes())
        profiles[manifest["profile"]] = {
            "manifest_sha256": file_digest(directory / "manifest.json")["sha256"],
            "resources": {
                item["id"]: {"schema": item["schema"], "sha256": manifest["files"][item["path"]]["sha256"]}
                for item in manifest["resources"]
            },
        }
    return {"schema_version": 1, "pack_version": "0.1.0-synthetic.1", "profiles": profiles}


def test_two_profile_reproducible_assets_preserve_inputs(tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    stage_profile(first, "core", "synthetic.first")
    stage_profile(second, "temporal", "synthetic.second")
    inventory = inventory_for([first, second])
    inventory_path = tmp_path / "inventory.json"
    inventory_path.write_bytes(json_bytes(inventory))
    selected = verify_selection([second, first], read_inventory(inventory_path))
    before = {
        path: file_digest(path) for directory in (first, second) for path in directory.rglob("*") if path.is_file()
    }
    receipts = build_profiles(selected, tmp_path / "result", tmp_path / "repeated")
    assert [item["profile"] for item in receipts] == ["core", "temporal"]
    assert [sorted(item["resources"]) for item in receipts] == [["synthetic.first"], ["synthetic.second"]]
    for item in receipts:
        archive = tmp_path / "result" / item["archive"]["path"]
        repeated = tmp_path / "repeated" / item["profile"] / archive.name
        assert file_digest(archive) == file_digest(repeated)
    assert all(file_digest(path) == digest for path, digest in before.items())


@pytest.mark.parametrize("field", ["pack_version", "manifest_sha256", "schema", "sha256"])
def test_unresolved_review_pins_refused(tmp_path: Path, field: str) -> None:
    staged = tmp_path / "staged"
    stage_profile(staged, "core", "synthetic.signal")
    raw = cast(dict[str, object], read_json(json_bytes(inventory_for([staged]))))
    profile = cast(dict[str, object], cast(dict[str, object], raw["profiles"])["core"])
    resource = cast(dict[str, object], cast(dict[str, object], profile["resources"])["synthetic.signal"])
    target = raw if field == "pack_version" else profile if field == "manifest_sha256" else resource
    target[field] = None
    inventory = tmp_path / "inventory.json"
    inventory.write_bytes(json_bytes(raw))
    with pytest.raises(PackError, match="Unresolved or invalid"):
        read_inventory(inventory)


def test_conflicting_membership_and_pins_refused(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_profile(staged, "core", "synthetic.signal")
    inventory = inventory_for([staged])
    pin = inventory["profiles"]["core"]
    pin["resources"]["synthetic.signal"]["sha256"] = "0" * 64
    with pytest.raises(PackError, match="membership, schema or prepared hash"):
        verify_selection([staged], inventory)
    inventory = inventory_for([staged])
    pin = inventory["profiles"]["core"]
    pin["manifest_sha256"] = "0" * 64
    with pytest.raises(PackError, match="Manifest differs from reviewed pin"):
        verify_selection([staged], inventory)
    inventory = inventory_for([staged])
    inventory["pack_version"] = "0.1.0-synthetic.2"
    with pytest.raises(PackError, match="Pack version differs"):
        verify_selection([staged], inventory)


def test_duplicate_or_incomplete_profile_selection_refused(tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    stage_profile(first, "core", "synthetic.first")
    stage_profile(second, "temporal", "synthetic.second")
    inventory = inventory_for([first, second])
    with pytest.raises(PackError, match="profile set differs"):
        verify_selection([first], inventory)
    with pytest.raises(PackError, match="Duplicate staged profile"):
        verify_selection([first, first, second], inventory)
    duplicate = tmp_path / "duplicate"
    stage_profile(duplicate, "spatial", "synthetic.first")
    path = tmp_path / "inventory.json"
    path.write_bytes(json_bytes(inventory_for([first, duplicate])))
    with pytest.raises(PackError, match="Ambiguous resource"):
        read_inventory(path)


def test_all_new_profiles_require_notice_completeness(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = stage_profile(staged, "core", "synthetic.signal")
    notice = staged / "THIRD_PARTY_NOTICES.md"
    notice.write_text("# Old incomplete source index\n", encoding="utf-8")
    manifest["files"]["THIRD_PARTY_NOTICES.md"] = file_digest(notice)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="Public notice index"):
        verify_selection([staged], inventory_for([staged]))


def test_changed_payload_is_not_rebound_by_build(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_profile(staged, "core", "synthetic.signal")
    selected = verify_selection([staged], inventory_for([staged]))
    (staged / "resources/signal.json").write_bytes(b"{}")
    with pytest.raises(PackError, match="does not match the manifest"):
        build_profiles(selected, tmp_path / "result", tmp_path / "repeated")
    assert not (tmp_path / "result/assets/core").exists()


def test_observed_inventory_must_match_full_pins(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = stage_profile(staged, "core", "synthetic.signal")
    inventory = inventory_for([staged])
    selected = verify_selection([staged], inventory)
    resource = manifest["resources"][0]
    observed_resource: dict[str, object] = {
        "id": resource["id"],
        "schema": resource["schema"],
        "sha256": manifest["files"][resource["path"]]["sha256"],
    }
    observed_profile: dict[str, object] = {
        "pack_version": inventory["pack_version"],
        "profile": "core",
        "manifest_sha256": inventory["profiles"]["core"]["manifest_sha256"],
        "resource_ids": ["synthetic.signal"],
        "resources": [observed_resource],
    }
    observed: dict[str, object] = {"toolkit_version": "0.0.0.dev0", "profiles": [observed_profile]}
    assert check_observed_inventory(observed, selected, inventory) == "0.0.0.dev0"
    # A verified installed inventory is independent of historic software metadata.
    observed["toolkit_version"] = "0.1.0.dev2"
    assert check_observed_inventory(observed, selected, inventory) == "0.1.0.dev2"
    observed_resource["sha256"] = "0" * 64
    with pytest.raises(PackError, match="Installed resource hashes or schemas differ"):
        check_observed_inventory(observed, selected, inventory)
    observed["profiles"] = []
    with pytest.raises(PackError, match="inventory is incomplete"):
        check_observed_inventory(observed, selected, inventory)


def test_unrelated_wheel_cannot_be_recorded_as_toolkit_evidence(tmp_path: Path) -> None:
    wheel = tmp_path / "unrelated-1.0.0-py3-none-any.whl"
    wheel.write_bytes(b"Filename identity is checked before installation")
    wheelhouse = tmp_path / "wheelhouse"
    wheelhouse.mkdir()
    output = tmp_path / "accepted"
    with pytest.raises(PackError, match="must be a pmp-toolkit wheel"):
        accept_distribution(
            [],
            tmp_path / "inventory.json",
            wheel,
            wheelhouse,
            output,
            toolkit_commit="1" * 40,
            datapack_commit="2" * 40,
        )
    assert not output.exists()


def test_two_profile_acceptance_with_current_toolkit_wheel(tmp_path: Path) -> None:
    wheel_arg = os.environ.get("DATAPACK_TEST_TOOLKIT_WHEEL")
    if wheel_arg is None:
        pytest.skip("Set DATAPACK_TEST_TOOLKIT_WHEEL to a current compatible Toolkit wheel")
    wheelhouse_arg = os.environ.get("DATAPACK_TEST_TOOLKIT_WHEELHOUSE")
    if wheelhouse_arg is None:
        pytest.fail("Set DATAPACK_TEST_TOOLKIT_WHEELHOUSE to the local dependency wheels")
    wheel = Path(wheel_arg).resolve(strict=True)
    wheelhouse = Path(wheelhouse_arg).resolve(strict=True)
    _, wheel_version, _, _ = parse_wheel_filename(wheel.name)
    first, second = tmp_path / "first", tmp_path / "second"
    for directory, profile, identifier in (
        (first, "core", "synthetic.signal"),
        (second, "temporal", "synthetic.second"),
    ):
        manifest = stage_profile(directory, profile, identifier)
        manifest["toolkit_versions"] = [str(wheel_version)] if directory == first else ["0.1.0.dev1"]
        assert (str(wheel_version) in manifest["toolkit_versions"]) == (directory == first)
        (directory / "manifest.json").write_bytes(json_bytes(manifest))
    inventory = inventory_for([first, second])
    inventory_path = tmp_path / "reviewed-inventory.json"
    inventory_path.write_bytes(json_bytes(inventory))
    before = {
        path: file_digest(path) for directory in (first, second) for path in directory.rglob("*") if path.is_file()
    }
    # Corrupt a prepared file without rebinding: the complete-output transaction
    # must roll back even though staging and manifest preflight have passed.
    payload = first / "resources/signal.json"
    original = payload.read_bytes()
    payload.write_bytes(b"{}")
    output = tmp_path / "accepted"
    with pytest.raises(PackError, match="does not match the manifest"):
        accept_distribution(
            [first, second],
            inventory_path,
            wheel,
            wheelhouse,
            output,
            toolkit_commit="1" * 40,
            datapack_commit="2" * 40,
        )
    assert not output.exists()
    assert not list(tmp_path.glob(".distribution-*"))
    payload.write_bytes(original)
    receipt_path = accept_distribution(
        [second, first],
        inventory_path,
        wheel,
        wheelhouse,
        output,
        toolkit_commit="1" * 40,
        datapack_commit="2" * 40,
    )
    receipt = cast(dict[str, object], read_json(receipt_path.read_bytes()))
    assert receipt["toolkit"] == {"version": str(wheel_version), "wheel_name": wheel.name, **file_digest(wheel)}
    assert receipt["pack_version"] == inventory["pack_version"]
    assert receipt["distribution"] == "synthetic"
    profiles = cast(list[ProfileReceipt], receipt["profiles"])
    assert {item["profile"]: item["resources"] for item in profiles} == {
        name: item["resources"] for name, item in inventory["profiles"].items()
    }
    observed = cast(dict[str, object], receipt["observed_installed_toolkit"])
    assert check_observed_inventory(observed, verify_selection([first, second], inventory), inventory) == str(
        wheel_version
    )
    assert observed["synthetic_signal"] == {"samples": [0, 1, 2, 3], "signal": [11, 13, 17, 19]}
    installed = cast(list[dict[str, object]], observed["profiles"])
    core = next(record for record in installed if record["profile"] == "core")
    assert core["resources"] == [
        {
            "id": "synthetic.signal",
            "version": "1.0.0",
            "schema": "synthetic.signal-v1",
            "path": "resources/signal.json",
            "sha256": file_digest(payload)["sha256"],
            "source_ids": ["synthetic.samples"],
            "json_verified": True,
        }
    ]
    for item in profiles:
        archive = output / item["archive"]["path"]
        assert file_digest(archive) == {"sha256": item["archive"]["sha256"], "bytes": item["archive"]["bytes"]}
        source = first if item["profile"] == "core" else second
        with ZipFile(archive) as bundle:
            assert bundle.read("notices/synthetic.md") == (source / "notices/synthetic.md").read_bytes()
            assert bundle.read("verification/signal.md") == (source / "verification/signal.md").read_bytes()
    assert (output / "reviewed-inventory.json").read_bytes() == inventory_path.read_bytes()
    assert all(file_digest(path) == digest for path, digest in before.items())
    assert not list(tmp_path.glob(".distribution-*"))
    assert not (output / "venv").exists()


@pytest.mark.parametrize(
    "raw,message",
    [
        ([], "Expected an object"),
        ({}, "Unexpected or missing fields"),
        ({"schema_version": True, "pack_version": "1", "profiles": {}}, "Unsupported distribution inventory"),
        ({"schema_version": 1, "pack_version": "1", "profiles": {}}, "At least one reviewed profile"),
        (
            {
                "schema_version": 1,
                "pack_version": "1",
                "profiles": {"core": {"manifest_sha256": "bad", "resources": {}}},
            },
            "Invalid SHA-256",
        ),
        (
            {
                "schema_version": 1,
                "pack_version": "1",
                "profiles": {"core": {"manifest_sha256": "a" * 64, "resources": {}}},
            },
            "No resource membership",
        ),
    ],
)
def test_malformed_review_inventory(tmp_path: Path, raw: object, message: str) -> None:
    path = tmp_path / "reviewed.json"
    path.write_bytes(json_bytes(raw))
    with pytest.raises(PackError, match=message):
        read_inventory(path)


@pytest.mark.parametrize(
    "defect,message",
    [
        ("profiles", "did not return a profile inventory"),
        ("unknown", "Unexpected or duplicate installed profile"),
        ("duplicate", "Unexpected or duplicate installed profile"),
        ("pack_version", "Installed inventory differs"),
        ("manifest_sha256", "Installed inventory differs"),
        ("resource_ids", "Installed inventory differs"),
        ("resources", "Missing installed resource identities"),
        ("duplicate_resource", "Duplicate installed resource identity"),
    ],
)
def test_invalid_observed_profile(tmp_path: Path, defect: str, message: str) -> None:
    staged = tmp_path / "staged"
    stage_profile(staged, "core", "synthetic.signal")
    inventory = inventory_for([staged])
    pin = inventory["profiles"]["core"]
    resource = {"id": "synthetic.signal", **pin["resources"]["synthetic.signal"]}
    profile: dict[str, object] = {
        "profile": "core",
        "pack_version": inventory["pack_version"],
        "manifest_sha256": pin["manifest_sha256"],
        "resource_ids": [resource["id"]],
        "resources": [resource],
    }
    observed: dict[str, object] = {"toolkit_version": "1.2.3", "profiles": [profile]}
    if defect == "profiles":
        observed["profiles"] = {}
    elif defect == "unknown":
        profile["profile"] = "unreviewed"
    elif defect == "duplicate":
        observed["profiles"] = [profile, profile]
    elif defect == "duplicate_resource":
        profile["resources"] = [resource, resource]
    else:
        profile[defect] = None
    with pytest.raises(PackError, match=message):
        check_observed_inventory(observed, verify_selection([staged], inventory), inventory)


@pytest.mark.parametrize(
    "defect,message",
    [
        ("none", ""),
        ("archive", "Repeated build differs"),
        ("index", "Repeated build differs"),
        ("manifest", "Staging manifest changed"),
        ("wheel", "Wheel or reviewed inventory changed"),
        ("inventory", "Wheel or reviewed inventory changed"),
        ("version", "Observed Toolkit version differs"),
        ("payload", "does not match the manifest"),
        ("subprocess", "Offline Toolkit subprocess failed"),
    ],
)
def test_acceptance_transaction(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str, message: str) -> None:
    staged = tmp_path / "staged"
    stage_profile(staged, "core", "synthetic.signal")
    manifest = staged / "manifest.json"
    inventory = inventory_for([staged])
    inventory_path = tmp_path / "reviewed.json"
    inventory_path.write_bytes(json_bytes(inventory))
    wheel = tmp_path / "pmp_toolkit-1.2.3-py3-none-any.whl"
    wheel.write_bytes(b"fixture wheel bytes")
    output = tmp_path / "accepted"
    real_build = acceptance.build_pack

    def build(directory: Path, destination: Path) -> tuple[Path, Path]:
        archive, index = real_build(directory, destination)
        if destination.parent.name == "repeated":
            changed_file = {"archive": archive, "index": index, "manifest": manifest}.get(defect)
            if changed_file is not None:
                changed_file.write_bytes(changed_file.read_bytes() + b"\n")
        return archive, index

    def observe(*_args: object) -> dict[str, object]:
        changed_file = {"wheel": wheel, "inventory": inventory_path}.get(defect)
        if changed_file is not None:
            changed_file.write_bytes(changed_file.read_bytes() + b"\n")
        if defect == "subprocess":
            raise subprocess.CalledProcessError(1, ["offline-test"], stderr=b"installation failed")
        pin = inventory["profiles"]["core"]
        return {
            "toolkit_version": "9.9.9" if defect == "version" else "1.2.3",
            "profiles": [
                {
                    "profile": "core",
                    "pack_version": inventory["pack_version"],
                    "manifest_sha256": pin["manifest_sha256"],
                    "resource_ids": ["synthetic.signal"],
                    "resources": [{"id": "synthetic.signal", **pin["resources"]["synthetic.signal"]}],
                }
            ],
        }

    if defect == "payload":
        (staged / "resources/signal.json").write_bytes(b"{}")
    monkeypatch.setattr(acceptance, "build_pack", build)
    monkeypatch.setattr(acceptance, "_installed_inventory", observe)
    monkeypatch.setattr(
        "sys.argv",
        [
            "acceptance",
            str(staged),
            "--inventory",
            str(inventory_path),
            "--toolkit-wheel",
            str(wheel),
            "--toolkit-commit",
            "1" * 40,
            "--datapack-commit",
            "2" * 40,
            "--wheelhouse",
            str(tmp_path),
            "--output",
            str(output),
        ],
    )
    if message:
        with pytest.raises(PackError, match=message):
            acceptance.main()
        assert not output.exists()
    else:
        acceptance.main()
        assert (output / "reviewed-inventory.json").read_bytes() == inventory_path.read_bytes()
        assert (output / "distribution-acceptance.json").is_file()
    assert not list(tmp_path.glob(".distribution-*"))


@pytest.mark.parametrize("defect", ["commit", "filename", "existing", "contained"])
def test_acceptance_preflight(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str) -> None:
    staged = tmp_path / "staged"
    staged.mkdir()
    wheel = tmp_path / ("broken.whl" if defect == "filename" else "pmp_toolkit-1.2.3-py3-none-any.whl")
    wheel.touch()
    output = staged / "acceptance" if defect == "contained" else tmp_path / "acceptance"
    if defect == "existing":
        output.mkdir()
    observe = Mock()
    monkeypatch.setattr(acceptance, "_installed_inventory", observe)
    message = {
        "commit": "full lowercase",
        "filename": "valid pmp-toolkit wheel",
        "existing": "already exists",
        "contained": "outside every input",
    }[defect]
    with pytest.raises(PackError, match=message):
        accept_distribution(
            [staged],
            tmp_path / "unused.json",
            wheel,
            tmp_path,
            output,
            toolkit_commit="bad" if defect == "commit" else "1" * 40,
            datapack_commit="2" * 40,
        )
    assert output.exists() == (defect == "existing")
    observe.assert_not_called()
