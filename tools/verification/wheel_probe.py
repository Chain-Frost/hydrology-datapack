"""Probe prepared profiles through a clean installed Toolkit, with networking refused.

Run with ``python -I wheel_probe.py REQUEST_JSON`` inside the clean environment.
This script uses only the standard library and the installed Toolkit runtime.
The request carries explicit local archives and trusted detached-index hashes;
it cannot select implicit latest profiles or download missing data.
"""

import json
import platform
import sys
import sysconfig
from importlib import import_module
from importlib.metadata import distributions, version
from pathlib import Path
from typing import NotRequired, TypedDict, cast


class ProfileRequest(TypedDict):
    """Identify a profile and files for offline installed-wheel verification."""

    archive: str
    index: str
    index_sha256: str


class ProbeRequest(TypedDict):
    """Describe the inputs to the isolated Toolkit probe."""

    data_root: str
    profiles: list[ProfileRequest]
    allow_synthetic: NotRequired[bool]


def reject_network(event: str, _: tuple[object, ...]) -> None:
    """Reject socket operations during the offline wheel probe."""
    if event.startswith("socket."):
        raise RuntimeError("Network use is incompatible with offline pack access")


def _identity(value: object) -> object:
    """Exercise the JSON provider without claiming dataset-specific qualification."""
    return value


def main(request_path: Path) -> None:
    """Run the isolated installed-wheel verification request."""
    sys.addaudithook(reject_network)
    toolkit = import_module("pmp_toolkit")
    if toolkit.__file__ is None:
        raise RuntimeError("Toolkit package location is unavailable")
    location = Path(toolkit.__file__).resolve()
    if not location.is_relative_to(Path(sysconfig.get_path("purelib")).resolve()):
        raise RuntimeError("Toolkit must be imported from the installed wheel")

    contract = import_module("pmp_toolkit.data.contract")
    installer = import_module("pmp_toolkit.data.installer")
    provider = import_module("pmp_toolkit.data.registry")
    request = cast(ProbeRequest, json.loads(request_path.read_bytes()))
    if not request["profiles"] or type(request.get("allow_synthetic", False)) is not bool:
        raise RuntimeError("Select profiles explicitly and use a boolean synthetic opt-in")
    root = Path(request["data_root"])
    if not root.is_absolute():
        raise RuntimeError("The probe data root must be absolute")
    profiles: list[dict[str, object]] = []
    registries: list[object] = []
    resources_seen: set[str] = set()
    result: dict[str, object] = {
        "toolkit_version": version("pmp-toolkit"),
        "python_version": platform.python_version(),
        # platform.platform() can query socket.gethostname() on Windows.
        "platform": sys.platform,
        "profiles": profiles,
        "installed_distributions": sorted(
            [{"name": item.metadata["Name"], "version": item.version} for item in distributions()],
            key=lambda item: item["name"].casefold(),
        ),
    }
    for selected in request["profiles"]:
        index_path, archive_path = Path(selected["index"]), Path(selected["archive"])
        if not index_path.is_absolute() or not archive_path.is_absolute():
            raise RuntimeError("Probe archive and index paths must be absolute")
        trusted = contract.TrustedIndex(index_path, selected["index_sha256"])
        installed = installer.install_pack(trusted, archive_path, root)
        if installer.install_pack(trusted, archive_path, root) != installed:
            raise RuntimeError("Identical installation did not preserve the selected profile")
        registry = provider.Registry(root, trusted, allow_synthetic=request.get("allow_synthetic", False))
        registry.verify()
        single = provider.RegistrySet((registry,))
        registries.append(registry)
        resources: list[dict[str, object]] = []
        source_ids_seen: set[str] = set()
        notice_paths = {"THIRD_PARTY_NOTICES.md"}
        resource_ids = cast(tuple[str, ...], registry.resource_ids())
        for resource_id in resource_ids:
            if resource_id in resources_seen:
                raise RuntimeError(f"Distribution contains an ambiguous resource ID: {resource_id}")
            if single.resolve(resource_id) is not registry:
                raise RuntimeError(f"Single-profile lookup returned the wrong registry: {resource_id}")
            resources_seen.add(resource_id)
            metadata = registry.metadata(resource_id)
            reference = registry.reference(resource_id)
            for source_id in cast(tuple[str, ...], reference.source_ids):
                if source_id not in source_ids_seen:
                    source = registry.source(source_id)
                    notice_paths.add(source["notice"])
                    source_ids_seen.add(source_id)
            item: dict[str, object] = {
                "id": reference.resource_id,
                "version": reference.resource_version,
                "schema": reference.resource_schema,
                "path": metadata["path"],
                "sha256": reference.sha256,
                "source_ids": list(reference.source_ids),
            }
            if metadata["format"] == "json":
                payload = registry.json_lookup(resource_id, metadata["schema"], _identity)
                item["json_verified"] = True
                if registry.distribution == "synthetic" and resource_id == "synthetic.signal":
                    result["synthetic_signal"] = payload
            resources.append(item)
        for notice_path in sorted(notice_paths):
            notice = cast(str, registry.notice(notice_path))
            if not notice.strip().strip("\ufeff").strip():
                raise RuntimeError(f"Installed source notice is blank: {notice_path}")
        profiles.append(
            {
                "pack_version": registry.pack.pack_version,
                "profile": registry.pack.profile,
                "manifest_sha256": registry.pack.manifest_sha256,
                "resource_ids": list(resource_ids),
                "resources": resources,
            }
        )
    # The installed provider rejects mixed versions and conflicting profile pins.
    selection = provider.RegistrySet(tuple(registries))
    for resource_id in sorted(resources_seen):
        selection.resolve(resource_id)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
