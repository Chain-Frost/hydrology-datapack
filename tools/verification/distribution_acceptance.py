"""Build and verify explicitly reviewed profiles with a current installed Toolkit wheel.

This is release preparation, not publication or scientific admission. Input
manifests, prepared resources, evidence and notices are never rewritten.
"""

import argparse
import hashlib
import os
import re
import subprocess
import tempfile
import venv
from collections.abc import Sequence
from pathlib import Path
from typing import TypedDict, cast

from packaging.utils import InvalidWheelFilename, parse_wheel_filename

from tools.contract import (
    MANIFEST_NAME,
    MAX_MANIFEST,
    Digest,
    Manifest,
    PackError,
    file_digest,
    json_bytes,
    parse_manifest,
    read_json,
    read_limited,
    require_regular,
)
from tools.preparation.build_pack import build_pack
from tools.preparation.source_notices import verify_notice_index

PROBE = Path(__file__).with_name("wheel_probe.py")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_COMMIT = re.compile(r"[0-9a-f]{40}")


class ResourcePin(TypedDict):
    """Identify the reviewed schema and payload SHA-256 of one resource."""

    schema: str
    sha256: str


class ProfilePin(TypedDict):
    """Bind a reviewed manifest digest and its resource inventory."""

    manifest_sha256: str
    resources: dict[str, ResourcePin]


class Inventory(TypedDict):
    """Identify a pack version and its reviewed profile pins."""

    schema_version: int
    pack_version: str
    profiles: dict[str, ProfilePin]


class PreparedProfile(TypedDict):
    """Bind a validated staged directory to its manifest."""

    staged: Path
    manifest: Manifest
    manifest_sha256: str


class AssetReceipt(Digest):
    """Record the filename, size and digest of a distribution asset."""

    path: str


class ProfileReceipt(TypedDict):
    """Record the reproducible archive and index evidence for a profile."""

    profile: str
    distribution: str
    manifest_sha256: str
    archive: AssetReceipt
    index: AssetReceipt
    resources: dict[str, ResourcePin]


def _object(value: object, keys: set[str] | None, label: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise PackError(f"Expected an object for {label}")
    mapping = cast(dict[str, object], value)
    if keys is not None and mapping.keys() != keys:
        raise PackError(f"Unexpected or missing fields in {label}")
    return mapping


def _text(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PackError(f"Unresolved or invalid {label}; complete and review the inventory first")
    return value


def _digest(value: object, label: str) -> str:
    text = _text(value, label)
    if not _SHA256.fullmatch(text):
        raise PackError(f"Invalid SHA-256 for {label}")
    return text


def read_inventory(path: Path) -> Inventory:
    """Require a fully pinned inventory, refusing all unresolved draft fields."""
    require_regular(path)
    data = _object(
        read_json(read_limited(path, MAX_MANIFEST)), {"schema_version", "pack_version", "profiles"}, "inventory"
    )
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise PackError("Unsupported distribution inventory schema version")
    version = _text(data["pack_version"], "pack version")
    profiles = _object(data["profiles"], None, "profiles")
    if not profiles:
        raise PackError("At least one reviewed profile is required")
    pinned: dict[str, ProfilePin] = {}
    all_ids: set[str] = set()
    for name, value in profiles.items():
        entry = _object(value, {"manifest_sha256", "resources"}, f"profile {name}")
        digest = _digest(entry["manifest_sha256"], f"manifest for {name}")
        resources = _object(entry["resources"], None, f"resources for {name}")
        if not resources:
            raise PackError(f"No resource membership specified for {name}")
        resource_pins: dict[str, ResourcePin] = {}
        for identifier, value in resources.items():
            if identifier in all_ids:
                raise PackError(f"Ambiguous resource across selected profiles: {identifier}")
            all_ids.add(identifier)
            pin = _object(value, {"schema", "sha256"}, f"resource {identifier}")
            resource_pins[identifier] = {
                "schema": _text(pin["schema"], f"schema for {identifier}"),
                "sha256": _digest(pin["sha256"], f"prepared resource {identifier}"),
            }
        pinned[name] = {"manifest_sha256": digest, "resources": resource_pins}
    return {"schema_version": 1, "pack_version": version, "profiles": pinned}


def verify_selection(staged: Sequence[Path], inventory: Inventory) -> dict[str, PreparedProfile]:
    """Match actual manifests/resources to independent review pins without rebinding."""
    selected: dict[str, PreparedProfile] = {}
    distributions: set[str] = set()
    for directory in staged:
        require_regular(directory, directory=True)
        require_regular(directory / MANIFEST_NAME)
        raw = read_limited(directory / MANIFEST_NAME, MAX_MANIFEST)
        manifest = parse_manifest(raw)
        profile = manifest["profile"]
        if profile in selected:
            raise PackError(f"Duplicate staged profile: {profile}")
        if manifest["pack_version"] != inventory["pack_version"]:
            raise PackError(f"Pack version differs from reviewed inventory: {profile}")
        if profile not in inventory["profiles"]:
            raise PackError(f"Unreviewed profile: {profile}")
        expected = inventory["profiles"][profile]
        digest = hashlib.sha256(raw).hexdigest()
        if digest != expected["manifest_sha256"]:
            raise PackError(f"Manifest differs from reviewed pin: {profile}")
        actual = {
            item["id"]: {"schema": item["schema"], "sha256": manifest["files"][item["path"]]["sha256"]}
            for item in manifest["resources"]
        }
        if actual != expected["resources"]:
            raise PackError(f"Resource membership, schema or prepared hash differs: {profile}")
        # New local candidates carry the same disclosure completeness as public profiles.
        # This does not retrofit or mutate old sealed private/synthetic packs.
        verify_notice_index(directory, manifest)
        distributions.add(manifest["distribution"])
        selected[profile] = {"staged": directory, "manifest": manifest, "manifest_sha256": digest}
    if selected.keys() != inventory["profiles"].keys():
        raise PackError("Selected profile set differs from reviewed inventory")
    if len(distributions) != 1:
        raise PackError("A distribution cannot mix public, authorised-local and synthetic profiles")
    return selected


def build_profiles(selected: dict[str, PreparedProfile], result: Path, repeated: Path) -> list[ProfileReceipt]:
    """Build every profile twice and retain only matching release assets."""
    receipts: list[ProfileReceipt] = []
    for name, profile in sorted(selected.items()):
        archive, index = build_pack(profile["staged"], result / "assets" / name)
        repeat_archive, repeat_index = build_pack(profile["staged"], repeated / name)
        archive_digest, index_digest = file_digest(archive), file_digest(index)
        if archive_digest != file_digest(repeat_archive) or index_digest != file_digest(repeat_index):
            raise PackError(f"Repeated build differs: {name}")
        # Both builds must still bind the independently reviewed target manifest.
        observed_manifest = file_digest(profile["staged"] / MANIFEST_NAME)["sha256"]
        if observed_manifest != profile["manifest_sha256"]:
            raise PackError(f"Staging manifest changed during acceptance: {name}")
        manifest = profile["manifest"]
        receipts.append(
            {
                "profile": name,
                "distribution": manifest["distribution"],
                "manifest_sha256": profile["manifest_sha256"],
                "archive": {"path": archive.relative_to(result).as_posix(), **archive_digest},
                "index": {"path": index.relative_to(result).as_posix(), **index_digest},
                "resources": {
                    item["id"]: {"schema": item["schema"], "sha256": manifest["files"][item["path"]]["sha256"]}
                    for item in sorted(manifest["resources"], key=lambda item: item["id"])
                },
            }
        )
    return receipts


def _installed_inventory(
    wheel: Path,
    wheelhouse: Path,
    profiles: list[ProfileReceipt],
    result: Path,
    temporary: Path,
) -> dict[str, object]:
    environment = temporary / "venv"
    venv.create(environment, with_pip=True)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run(
        [
            python,
            "-I",
            "-m",
            "pip",
            "--isolated",
            "install",
            "--no-index",
            "--only-binary=:all:",
            "--find-links",
            wheelhouse,
            wheel,
        ],
        cwd=temporary,
        check=True,
        capture_output=True,
        text=True,
    )
    request = {
        "data_root": str(temporary / "installed"),
        "allow_synthetic": profiles[0]["distribution"] == "synthetic",
        "profiles": [
            {
                "archive": str(result / item["archive"]["path"]),
                "index": str(result / item["index"]["path"]),
                "index_sha256": item["index"]["sha256"],
            }
            for item in profiles
        ],
    }
    request_path = temporary / "probe-request.json"
    request_path.write_bytes(json_bytes(request))
    completed = subprocess.run(
        [python, "-I", PROBE, request_path],
        cwd=temporary,
        check=True,
        capture_output=True,
    )
    return _object(read_json(completed.stdout), None, "installed Toolkit receipt")


def check_observed_inventory(
    observed: dict[str, object], selected: dict[str, PreparedProfile], inventory: Inventory
) -> str:
    """Check the installed inventory against reviewed pins and return the Toolkit version."""
    version = _text(observed.get("toolkit_version"), "observed Toolkit version")
    value = observed.get("profiles")
    if not isinstance(value, list):
        raise PackError("Installed Toolkit did not return a profile inventory")
    profiles = cast(list[object], value)
    seen: set[str] = set()
    for value in profiles:
        profile = _object(value, None, "observed profile")
        name = _text(profile.get("profile"), "observed profile identity")
        if name in seen or name not in selected:
            raise PackError(f"Unexpected or duplicate installed profile: {name}")
        seen.add(name)
        expected = inventory["profiles"][name]
        if (
            profile.get("pack_version") != inventory["pack_version"]
            or profile.get("manifest_sha256") != expected["manifest_sha256"]
            or profile.get("resource_ids") != sorted(expected["resources"])
        ):
            raise PackError(f"Installed inventory differs from reviewed profile: {name}")
        resources_value = profile.get("resources")
        if not isinstance(resources_value, list):
            raise PackError(f"Missing installed resource identities: {name}")
        actual: dict[str, ResourcePin] = {}
        for resource_value in cast(list[object], resources_value):
            resource = _object(resource_value, None, "installed resource")
            identifier = _text(resource.get("id"), "installed resource ID")
            if identifier in actual:
                raise PackError(f"Duplicate installed resource identity: {identifier}")
            actual[identifier] = {
                "schema": _text(resource.get("schema"), "installed schema"),
                "sha256": _digest(resource.get("sha256"), "installed prepared hash"),
            }
        if actual != expected["resources"]:
            raise PackError(f"Installed resource hashes or schemas differ: {name}")
    if seen != selected.keys():
        raise PackError("Installed profile inventory is incomplete")
    return version


def accept_distribution(
    staged: Sequence[Path],
    inventory_path: Path,
    wheel: Path,
    wheelhouse: Path,
    output: Path,
    *,
    toolkit_commit: str,
    datapack_commit: str,
) -> Path:
    """Verify reproducible profile builds and offline installed Toolkit access.

    Parameters
    ----------
    staged : Sequence[Path]
        Staged profile directories selected for verification.
    inventory_path : Path
        Independently reviewed JSON inventory of expected manifest and resource pins.
    wheel : Path
        Built pmp-toolkit wheel used for the isolated install.
    wheelhouse : Path
        Local directory containing runtime dependency wheels.
    output : Path
        New acceptance directory outside the staged profiles.
    toolkit_commit : str
        Declared Toolkit build revision, as a full lowercase commit SHA.
    datapack_commit : str
        Declared Datapack revision, as a full lowercase commit SHA.

    Returns
    -------
    Path
        Acceptance directory containing reproducible assets and verification evidence.

    Raises
    ------
    PackError
        If the inputs, reproducibility or observed installed inventory fail validation.
    """
    if not _COMMIT.fullmatch(toolkit_commit) or not _COMMIT.fullmatch(datapack_commit):
        raise PackError("Declared build commits must be full lowercase 40-character SHAs")
    wheel, wheelhouse, inventory_path, output = (
        path.absolute() for path in (wheel, wheelhouse, inventory_path, output)
    )
    require_regular(wheel)
    require_regular(wheelhouse, directory=True)
    try:
        wheel_distribution, wheel_version, _, _ = parse_wheel_filename(wheel.name)
    except InvalidWheelFilename as error:
        raise PackError("Toolkit installation input must be a valid pmp-toolkit wheel") from error
    if wheel_distribution != "pmp-toolkit":
        raise PackError("Toolkit installation input must be a pmp-toolkit wheel")
    if output.exists() or output.is_symlink():
        raise PackError(f"Acceptance destination already exists: {output}")
    if any(output.resolve().is_relative_to(directory.resolve()) for directory in staged):
        raise PackError("Acceptance output must be outside every input staging profile")
    inventory_digest = file_digest(inventory_path)
    inventory = read_inventory(inventory_path)
    selected = verify_selection(staged, inventory)
    wheel_digest = file_digest(wheel)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".distribution-", dir=output.parent) as scratch:
        temporary = Path(scratch)
        result = temporary / "result"
        result.mkdir()
        profiles = build_profiles(selected, result, temporary / "repeated")
        observed = _installed_inventory(wheel, wheelhouse, profiles, result, temporary)
        toolkit_version = check_observed_inventory(observed, selected, inventory)
        if toolkit_version != str(wheel_version):
            raise PackError("Observed Toolkit version differs from the supplied wheel version")
        if file_digest(wheel) != wheel_digest or file_digest(inventory_path) != inventory_digest:
            raise PackError("Wheel or reviewed inventory changed during acceptance")
        receipt = {
            "schema_version": 1,
            "pack_version": inventory["pack_version"],
            "distribution": profiles[0]["distribution"],
            "profiles": profiles,
            "reviewed_inventory": inventory_digest,
            "toolkit": {"version": toolkit_version, "wheel_name": wheel.name, **wheel_digest},
            "declared_build_commits": {"toolkit": toolkit_commit, "datapack": datapack_commit},
            "acceptance_tool_sha256": file_digest(Path(__file__))["sha256"],
            "installed_probe_sha256": file_digest(PROBE)["sha256"],
            "observed_installed_toolkit": observed,
            "checks": {
                "reproducible_assets": "passed",
                "manifest_and_resource_pins": "passed",
                "source_notice_and_transformation_completeness": "passed",
                "offline_installed_toolkit_inventory": "passed",
            },
            "limitations": [
                "Source commit labels are supplied build evidence; wheel bytes and installed version are observed.",
                "Wheel hashes are evidence for this run, not a permanent runtime compatibility restriction.",
                "Scientific qualification, source-rights decisions and engineering adoption are not performed here.",
                "No source extraction, conversion, normalization, fitting or publication is performed.",
            ],
        }
        (result / "reviewed-inventory.json").write_bytes(inventory_path.read_bytes())
        (result / "distribution-acceptance.json").write_bytes(json_bytes(receipt))
        result.rename(output)
    return output / "distribution-acceptance.json"


def main() -> None:
    """Run the distribution acceptance command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", nargs="+", type=Path, help="Explicit newly prepared profile directories")
    parser.add_argument("--inventory", required=True, type=Path, help="Reviewed complete manifest/resource pins")
    parser.add_argument("--toolkit-wheel", required=True, type=Path)
    parser.add_argument("--toolkit-commit", required=True, help="Declared source SHA used to build the tested wheel")
    parser.add_argument("--datapack-commit", required=True, help="Declared preparation/acceptance source SHA")
    parser.add_argument("--wheelhouse", required=True, type=Path, help="Local compatible Toolkit dependency wheels")
    parser.add_argument("--output", required=True, type=Path, help="New acceptance output directory")
    args = parser.parse_args()
    try:
        receipt = accept_distribution(
            cast(list[Path], args.staged),
            args.inventory,
            args.toolkit_wheel,
            args.wheelhouse,
            args.output,
            toolkit_commit=args.toolkit_commit,
            datapack_commit=args.datapack_commit,
        )
    except subprocess.CalledProcessError as error:
        detail = error.stderr or error.stdout or "No subprocess diagnostics returned"
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", errors="replace")
        raise PackError(f"Offline Toolkit subprocess failed ({error.returncode}): {detail}") from error
    print(receipt)


if __name__ == "__main__":
    main()
