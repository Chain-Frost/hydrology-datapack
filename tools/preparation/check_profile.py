"""Preflight an existing reviewed staging manifest against the initial profile proposal.

This development tool does not generate rights decisions or recompute trusted
manifest digests. It neither builds nor installs a pack.
"""

import argparse
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from tools.contract import (
    MANIFEST_NAME,
    MAX_MANIFEST,
    SCHEMAS,
    Manifest,
    PackError,
    Resource,
    parse_manifest,
    read_json,
    read_limited,
    require_regular,
    verify_stream,
)
from tools.preparation.gsdm_dda import validate_payload as validate_dda
from tools.preparation.gtsmr_depth_area import validate_payload as validate_depth_area


class CatalogueResource(TypedDict):
    """Describe a proposed resource entry and its unit contract."""

    id: str
    profile: str
    schema: str
    path: str
    format: str
    crs: NotRequired[str]
    units: NotRequired[str]
    layer: NotRequired[str]


class Catalogue(TypedDict):
    """Group the proposed resource catalogue entries."""

    resources: list[CatalogueResource]


class ResourceWithUnits(Resource):
    """Describe a staged resource with an explicit unit declaration."""

    units: str


def check_profile(staged: Path) -> Manifest:
    """Preflight reviewed staging against the initial resource catalogue.

    Parameters
    ----------
    staged : Path
        Directory holding the reviewed manifest and local resource files.

    Returns
    -------
    Manifest
        Parsed manifest with verified file digests and catalogue metadata.

    Raises
    ------
    PackError
        If the manifest, file digests, catalogue metadata or supported JSON payloads fail verification.
    OSError
        If a required local file cannot be read.

    Notes
    -----
    Preflight preserves the expected digests from the manifest and verifies
    them against staged bytes. Scientific qualification and rights admission
    are separate steps.
    """
    require_regular(staged, directory=True)
    manifest_path = staged / MANIFEST_NAME
    require_regular(manifest_path)
    manifest = parse_manifest(read_limited(manifest_path, MAX_MANIFEST))
    catalogue = cast(Catalogue, read_json((SCHEMAS / "resource-catalogue-proposal.json").read_bytes()))
    expected = {item["id"]: item for item in catalogue["resources"] if item["profile"] == manifest["profile"]}
    if not expected:
        raise PackError("Profile is outside the initial resource catalogue")
    resources = cast(list[ResourceWithUnits], manifest["resources"])
    if {item["id"] for item in resources} != expected.keys():
        raise PackError("Profile membership does not match the proposed catalogue")
    for item in resources:
        entry = expected[item["id"]]
        if (
            item["schema"] != entry["schema"]
            or item["path"] != entry["path"]
            or item["format"] != entry["format"]
            or item.get("crs") != entry.get("crs")
            or item.get("layer") != entry.get("layer")
            or ("units" in entry and item["units"] != entry["units"])
        ):
            raise PackError(f"Resource metadata differs from the proposed catalogue: {item['id']}")

    # The reviewed manifest contains the expected digests. Never replace them
    # with computed hashes if bytes have changed since review.
    for name, digest in manifest["files"].items():
        path = staged / name
        for parent in path.parents:
            if parent == staged:
                break
            require_regular(parent, directory=True)
        require_regular(path)
        with path.open("rb") as stream:
            verify_stream(stream, digest)

    for item in resources:
        if item["format"] != "json":
            continue
        path = staged / item["path"]
        payload = read_json(read_limited(path, 16 * 1024**2))
        if item["schema"] == "gsdm.dda-v1":
            validate_dda(payload)
        elif item["schema"] == "gtsmr.depth-area-v1":
            table = validate_depth_area(payload)
            if item["id"] != f"gtsmr.depth-area.{table['table_kind']}":
                raise PackError(f"GTSMR table kind does not match resource ID: {item['id']}")
        else:
            raise PackError(f"No initial payload validator: {item['schema']}")
    return manifest


def main() -> None:
    """Run the check profile command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", type=Path, help="reviewed private or synthetic staging directory")
    args = parser.parse_args()
    manifest = check_profile(cast(Path, args.staged))
    print(
        f"Preflight passed for {manifest['pack_version']}/{manifest['profile']}: "
        f"{len(manifest['resources'])} resources, {len(manifest['files'])} verified files. "
        "Not scientific or legal admission."
    )


if __name__ == "__main__":
    main()
