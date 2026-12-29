"""Reproduce the exact 1.3.1 GSAM supplement from the reviewed private staging area."""

import argparse
import hashlib
import tempfile
from pathlib import Path

from tools.contract import (
    MANIFEST_NAME,
    NOTICE_INDEX,
    Decision,
    PackError,
    file_digest,
    json_bytes,
    parse_manifest,
    read_limited,
    require_regular,
)
from tools.preparation.gsam_preburst_profile import verify_profile
from tools.preparation.source_notices import render_notice_index, verify_notice_index

MANIFEST_SHA256 = "d420cd8f44872ca26eb110b5556a15f764b1de83d3db84ac741d6c35f5934415"
CONFIRMATION = "https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7949705402"
_SCOPE = (
    "The project owner confirmed on 22 December 2026 that BoM permission covers commercial "
    "engineering use and onward distribution of the prepared JSON for this workbook. "
    "Retain the source notices, copyright, disclaimer and transformation records. "
    "This confirmation excludes redistribution of the original workbook and other products."
)


class _Permission(Decision):
    basis: str
    date: str


def stage_supplement(donor: Path, media: Path, destination: Path) -> None:
    """Check both original workbooks and preserve the donor. Expose only the pinned candidate."""
    if destination.exists() or destination.is_symlink():
        raise PackError("Use an unused staging destination")
    if any(destination.resolve().is_relative_to(path.resolve()) for path in (donor, media)):
        raise PackError("Staging must be outside both source directories")
    tables = media / "temporal_distributions" / "pre_burst_temporal_distributions"
    manifest = verify_profile(
        donor,
        coastal=read_limited(tables / "pre_burst_coastal.xls", 1024**2),
        inland=read_limited(tables / "pre_burst_inland.xls", 1024**2),
    )
    if manifest["pack_version"] != "1.3.0-local.1":
        raise PackError("Expected the reviewed GSAM donor")
    readme = read_limited(media / "readme.txt", 1024**2)
    manifest.update(distribution="public", pack_version="1.3.1", toolkit_versions=["0.1.3"])
    require_regular(destination.parent, directory=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "candidate"
        stage.mkdir()

        def write(name: str, data: bytes) -> None:
            path = stage / name
            path.parent.mkdir(exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
            manifest["files"][name] = file_digest(path)

        for source in manifest["sources"].values():
            original = source["original_name"]
            title = source["title"]
            url = source["official_url"]
            archive_digest = source["acquisition_id"].rsplit("-", 1)[-1]
            workbook_digest = source["sha256"]
            notice = f"""# {title}

Bureau of Meteorology, Australia. Copyright Commonwealth of Australia.
GSAM Version 1, October 2006. Acquired from the [original CD archive](<{url}>)
on 22 December 2026. Archive SHA-256 `{archive_digest}`.
Member `GSAM_CD_Oct_06/temporal_distributions/pre_burst_temporal_distributions/{original}`.
Workbook SHA-256 `{workbook_digest}`.

## Project-produced JSON from {original}

{_SCOPE} See the [owner confirmation](<{CONFIRMATION}>) and
[per-series transformation records](../THIRD_PARTY_NOTICES.md).
This supplement includes no original workbooks. The software licence does not apply to BoM data.

## Original media readme including copyright and disclaimer

Windows-1252 text reproduced in UTF-8. Original SHA-256 `{hashlib.sha256(readme).hexdigest()}`.

```
"""
            write(source["notice"], notice.encode() + readme.decode("cp1252").encode() + b"\n```\n")

        for item in manifest["resources"]:
            item["rights"] = _Permission(
                status="public-admitted", reviewer="Project owner", basis=f"{_SCOPE} {CONFIRMATION}", date="2026-12-22"
            )
            item["verification"]["known_limitations"] = (
                "Ordinary eligible historical annual GSAM bursts only. No transition inference, "
                "Inland 96 h, extrapolation or site adoption. Preserve both rounded columns."
            )
            for name in (item["path"], item["verification"]["evidence"]):
                data = read_limited(donor / name, 1024**2)
                if name.endswith(".md"):
                    data = data.replace(b"Extract Sheet1 Sheet1!", b"Extract Sheet1!")
                write(name, data)

        write(NOTICE_INDEX, render_notice_index(stage, manifest))
        raw = json_bytes(manifest)
        verify_notice_index(stage, parse_manifest(raw))
        if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
            raise PackError("Staging differs from the reviewed public GSAM manifest")
        (stage / MANIFEST_NAME).write_bytes(raw)
        stage.rename(destination)


def main() -> None:
    """Run the gsam preburst supplement command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("donor", type=Path)
    parser.add_argument("media", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    stage_supplement(args.donor, args.media, args.destination)


if __name__ == "__main__":
    main()
