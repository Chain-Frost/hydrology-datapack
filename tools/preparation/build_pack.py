"""Build a deterministic release asset and detached index from prepared resources."""

import argparse
import hashlib
import stat
import tempfile
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from tools.contract import (
    MANIFEST_NAME,
    MAX_ASSET,
    MAX_MANIFEST,
    PackError,
    asset_name,
    file_digest,
    json_bytes,
    parse_index,
    parse_manifest,
    read_limited,
    require_regular,
    verify_stream,
)
from tools.preparation.source_notices import verify_notice_index


def build_pack(staged: Path, output: Path) -> tuple[Path, Path]:
    """Build a reproducible Datapack v2 archive.

    Parameters
    ----------
    staged : Path
        Staged profile directory containing manifest.json and all bound files.
    output : Path
        Destination directory for the archive and detached index.

    Returns
    -------
    tuple[Path, Path]
        Paths to the generated ZIP and index, in that order.
    """
    require_regular(staged, directory=True)
    require_regular(staged / MANIFEST_NAME)
    manifest_data = read_limited(staged / MANIFEST_NAME, MAX_MANIFEST)
    manifest = parse_manifest(manifest_data)
    if manifest["distribution"] == "public":
        verify_notice_index(staged, manifest)
    version, profile = manifest["pack_version"], manifest["profile"]
    name = asset_name(version, profile)
    index_name = f"{name.removesuffix('.zip')}.index.json"

    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() or output.is_symlink():
        raise PackError(f"Build destination already exists: {output}")
    with tempfile.TemporaryDirectory(prefix=".build-", dir=output.parent) as temporary:
        result = Path(temporary) / "result"
        result.mkdir()
        bundle = result / name
        files = manifest["files"]
        with ZipFile(bundle, "x", compression=ZIP_STORED, allowZip64=False) as archive:
            for filename in sorted([MANIFEST_NAME, *files]):
                info = ZipInfo(filename)
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                if filename == MANIFEST_NAME:
                    archive.writestr(info, manifest_data)
                    continue
                source = staged / filename
                for parent in source.parents:
                    if parent == staged:
                        break
                    require_regular(parent, directory=True)
                require_regular(source)
                info.file_size = files[filename]["bytes"]
                with source.open("rb") as reader, archive.open(info, "w") as writer:
                    verify_stream(reader, files[filename], writer)

        if not 0 < bundle.stat().st_size <= MAX_ASSET:
            raise PackError("Built asset exceeds the GitHub Release size limit")
        index = {
            "schema_version": manifest["schema_version"],
            "pack_version": version,
            "profile": profile,
            "asset": {"name": name, **file_digest(bundle)},
            "manifest_sha256": hashlib.sha256(manifest_data).hexdigest(),
        }
        index_data = json_bytes(index)
        parse_index(index_data)
        (result / index_name).write_bytes(index_data)
        result.rename(output)
    return output / name, output / index_name


def main() -> None:
    """Run the build pack command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    for path in build_pack(args.staged, args.output):
        print(path)


if __name__ == "__main__":
    main()
