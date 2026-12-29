"""Stage a single-extraction distribution from the immutable v1.2 download, offline."""

import argparse
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from tools.contract import (
    MANIFEST_NAME,
    MAX_ASSET,
    Digest,
    Manifest,
    PackError,
    file_digest,
    json_bytes,
    parse_index,
    verify_stream,
)
from tools.verification.reference_install import install, verify_installed

SOURCE: Digest = {
    "bytes": 398369252,
    "sha256": "b2ae9d088bf168d9cc2cbffc943a47d605740def551bd762689dd1f2619ae4ea",
}
PROFILE = "hydrology-datapack-1.2.0-complete"
DIRECT = "hydrology-datapack-1.3.0-direct.zip"
WA = "resources/bom-ifd-wa-2016/bom_ifd_2016_wa-coverage.nc"
PREFIX = "profiles/complete/"
README = f"""Hydrology Datapack 1.3.0 | Direct download
Extract this archive once. Keep the folder structure and open pmp-gis.qgs in QGIS.
WA design rainfall: {PREFIX}{WA}
Resource inventory and file hashes: {PREFIX}manifest.json
Attribution, source links and transformations: {PREFIX}THIRD_PARTY_NOTICES.md
Check coverage, limitations and notices before use.

This layout preserves the complete 1.2.0 profile. For PMP Toolkit use the separate
{PROFILE}.zip, detached index and project.json instead.
""".encode()


def validate_viewer(data: bytes, manifest: Manifest, *, prefix: str = PREFIX) -> bytes:
    """Rewrite legacy QGIS paths and validate the resulting project references.

    Parameters
    ----------
    data : bytes
        Original QGIS project XML.
    manifest : Manifest
        Manifest containing the expected resource paths.
    prefix : str, optional
        Project-relative directory prefix for manifest resource paths.

    Returns
    -------
    bytes
        QGIS project XML with retired vector and spatial profile paths replaced
        by their paths under the complete profile.

    Raises
    ------
    PackError
        If the layer tree differs from the map layers or references an unexpected resource.
    """
    # v1.2 map layers use the complete profile, but the layer tree still names retired profiles.
    for group in (b"vectors", b"spatial"):
        data = data.replace(b"./profiles/" + group + b"/resources/", b"./profiles/complete/resources/" + group + b"/")
    root = ET.fromstring(data)
    paths = {"./" + prefix + item["path"] for item in manifest["resources"]}
    layers = {layer.findtext("id"): layer.findtext("datasource", "") for layer in root.iter("maplayer")}
    tree = {layer.get("id"): layer.get("source", "") for layer in root.iter("layer-tree-layer")}
    if not layers or tree != layers or any(uri.partition("|")[0] not in paths for uri in layers.values()):
        raise PackError("QGIS layer and tree sources must match the direct resources")
    return data


def zip_member(name: str) -> ZipInfo:
    """Create deterministic ZIP metadata for a regular file."""
    info = ZipInfo(name)
    info.create_system = 3
    return info


def write_direct(target: Path, directory: Path, manifest: Manifest, viewer: bytes, *, readme: bytes = README) -> None:
    """Write the direct-download archive from the verified profile and viewer."""
    files = {MANIFEST_NAME: file_digest(directory / MANIFEST_NAME), **manifest["files"]}
    with ZipFile(target, "x", allowZip64=False) as archive:
        for name, data in (("README.txt", readme), ("pmp-gis.qgs", validate_viewer(viewer, manifest))):
            archive.writestr(zip_member(name), data)
        for name, digest in sorted(files.items()):
            with (directory / name).open("rb") as reader, archive.open(zip_member(PREFIX + name), "w") as writer:
                verify_stream(reader, digest, writer)
    if target.stat().st_size > MAX_ASSET:
        raise PackError("Direct download exceeds the release size limit")


def prepare(source: Path, output: Path) -> None:
    """Assemble the direct-download archive from local staged inputs."""
    if output.exists() or output.is_symlink():
        raise PackError("Choose a new staging directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        result = Path(work) / "assets"
        result.mkdir()
        index = result / f"{PROFILE}.index.json"
        bundle = result / f"{PROFILE}.zip"
        with source.open("rb") as stream:
            verify_stream(stream, SOURCE)
            with ZipFile(stream) as donor:
                viewer = donor.read("pmp-gis.qgs")
                index.write_bytes(donor.read("toolkit/" + index.name))
                (result / "project.json").write_bytes(donor.read("toolkit/project.json"))
                pinned = parse_index(index.read_bytes())
                with donor.open("toolkit/" + bundle.name) as reader, bundle.open("xb") as writer:
                    verify_stream(reader, pinned["asset"], writer)
        installed = install(index, bundle, Path(work) / "installed")
        manifest = verify_installed(installed, pinned)
        if manifest["distribution"] != "public" or len(manifest["resources"]) != 27 or WA not in manifest["files"]:
            raise PackError("Expected the public complete profile with WA design rainfall")
        write_direct(result / DIRECT, installed, manifest, viewer)
        checksums = {path.name: file_digest(path) for path in result.iterdir()}
        (result / "checksums.json").write_bytes(json_bytes(checksums))
        result.rename(output)


def main() -> None:
    """Run the direct download command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)
    print((args.output / "checksums.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
