"""Create a user-facing original-source and copyright index for a prepared profile."""

import argparse
from io import BytesIO
from pathlib import Path

from tools.contract import (
    MANIFEST_NAME,
    MAX_MANIFEST,
    NOTICE_INDEX,
    Manifest,
    PackError,
    parse_manifest,
    read_limited,
    require_regular,
    verify_stream,
)


def _one_line(value: str) -> str:
    # Metadata labels must not create extra Markdown headings or links.
    text = " ".join(value.split())
    for char in ("\\", "`", "*", "_", "[", "]", "<", ">", "|"):
        text = text.replace(char, "\\" + char)
    return text


def _read_pinned(staged: Path, manifest: Manifest, filename: str) -> bytes:
    path = staged / filename
    for parent in path.parents:
        if parent == staged:
            break
        require_regular(parent, directory=True)
    require_regular(path)
    digest = manifest["files"][filename]
    data = read_limited(path, digest["bytes"])
    verify_stream(BytesIO(data), digest)
    return data


def render_notice_index(staged: Path, manifest: Manifest) -> bytes:
    """Render original-source links and pointers to the unchanged local notices.

    The manifest must have passed v1 validation. This checks the actual notice
    bytes and their identity, not legal authority or online source availability.
    """
    require_regular(staged, directory=True)
    lines = [
        "# Original sources and copyright notices",
        "",
        f"Datapack version: {manifest['pack_version']} / profile: {manifest['profile']}.",
        "",
        "These prepared files are project-produced representations, not publisher-issued original datasets.",
        "The original, unmodified data can be obtained from the publisher links below.",
        "The accompanying source notices contain the applicable original copyright, licence and disclaimer.",
        "Third-party terms remain distinct from the Toolkit software licence.",
        "",
    ]
    for source_id, source in sorted(manifest["sources"].items()):
        notice = _read_pinned(staged, manifest, source["notice"])
        try:
            original = notice.decode("utf-8")
        except UnicodeDecodeError as error:
            raise PackError(f"Source notice must be UTF-8: {source_id}") from error
        if not original.strip().strip("\ufeff").strip():
            raise PackError(f"Missing original copyright/terms notice content: {source_id}")
        lines.extend(
            [
                f"## {source_id}",
                "",
                f"- Source: {_one_line(source['title'])}",
                f"- Edition: {_one_line(source['edition'])}",
                f"- Publisher: {_one_line(source['publisher'])}",
                f"- Rightsholder: {_one_line(source['rightsholder'])}",
                f"- Original unmodified data: <{source['official_url']}>",
                f"- Original file or archive member: {_one_line(source['original_name'])}",
                f"- Original source SHA-256: `{source['sha256']}`",
                f"- [Original copyright, licence and disclaimer](<{source['notice']}>) (included in this folder).",
                "",
                "Prepared resources:",
                "",
            ]
        )
        for resource in sorted(manifest["resources"], key=lambda item: item["id"]):
            if source_id not in resource["source_ids"]:
                continue
            layer = f"; layer: {_one_line(resource['layer'])}" if "layer" in resource else ""
            lines.extend(
                [
                    f"- `{resource['id']}` — [{resource['path']}](<{resource['path']}>){layer}",
                    f"  - Source locator: {_one_line(resource['locator'])}",
                    f"  - Preparation: {_one_line(resource['conversion']['method'])}",
                ]
            )
        lines.append("")
    return ("\n".join(lines) + "\n").encode("utf-8")


def verify_notice_index(staged: Path, manifest: Manifest) -> None:
    """Fail closed on missing, stale or incomplete public source directory."""
    expected = render_notice_index(staged, manifest)
    if _read_pinned(staged, manifest, NOTICE_INDEX) != expected:
        raise PackError("Public notice index must match the generated source directory")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", type=Path, help="New staging profile with reviewed source notices and v1 manifest")
    parser.add_argument("output", type=Path, help="New output file, for review before binding in the manifest")
    args = parser.parse_args()
    staged: Path = args.staged
    output: Path = args.output
    require_regular(staged, directory=True)
    require_regular(staged / MANIFEST_NAME)
    manifest = parse_manifest(read_limited(staged / MANIFEST_NAME, MAX_MANIFEST))
    data = render_notice_index(staged, manifest)
    require_regular(output.parent, directory=True)
    with output.open("xb") as stream:
        stream.write(data)
    print(f"Created {output}; review and bind to a new immutable profile before distribution")


if __name__ == "__main__":
    main()
