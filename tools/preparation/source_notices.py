"""Create a user-facing original-source and copyright index for a prepared profile."""

import argparse
import re
from io import BytesIO
from pathlib import Path

from tools.contract import (
    MANIFEST_NAME,
    MAX_MANIFEST,
    NOTICE_INDEX,
    Manifest,
    PackError,
    Resource,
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


_TRANSFORMATION_FIELDS = (
    "Preparation steps",
    "Value treatment",
    "Values and precision",
    "Structure and metadata",
    "Preserved",
)
_VALUE_TREATMENTS = ("unchanged", "changed", "reconstructed", "mixed", "not-applicable")


def _heading(lines: list[str], index: int) -> tuple[int, str] | None:
    text = lines[index].strip()
    match = re.fullmatch(r"(#{1,6})[ \t]+(.+)", text)
    if match is not None:
        return len(match[1]), re.sub(r"[ \t]+#+$", "", match[2]).strip()
    # Recognise setext variants of a transformation heading too, so they
    # cannot hide a second record from the uniqueness check.
    if text.startswith("Transformation:") and index + 1 < len(lines):
        underline = lines[index + 1].strip()
        if re.fullmatch(r"=+|-+", underline):
            return (1 if underline.startswith("=") else 2), text
    return None


def _transformation(staged: Path, manifest: Manifest, resource: Resource) -> dict[str, str]:
    """Read explicit, independently reviewed descriptions, not inferred changes."""
    identifier = resource["id"]
    data = _read_pinned(staged, manifest, resource["verification"]["evidence"])
    try:
        lines = data.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError as error:
        raise PackError(f"Transformation record must be UTF-8: {identifier}") from error
    title = f"Transformation: {identifier}"
    headings = [(i, _heading(lines, i)) for i in range(len(lines))]
    starts = [(i, item[0]) for i, item in headings if item is not None and item[1] == title]
    if len(starts) != 1 or starts[0][1] != 2:
        raise PackError(f"Expected exactly one transformation record (level 2): {identifier}")
    start = starts[0][0]
    fields: dict[str, str] = {}
    for i, heading in headings[start + 1 :]:
        if heading is not None and heading[0] <= 2:
            break
        match = re.fullmatch(r"(?:[-+*]|\d{1,9}[.)])[ \t]+(.+)", lines[i].strip())
        if match is None:
            continue
        name, separator, value = match[1].partition(":")
        name = name.strip()
        plain_name = name.strip("*_").strip()
        if plain_name not in _TRANSFORMATION_FIELDS:
            continue
        if name != plain_name:
            raise PackError(f"Unsupported transformation field syntax {plain_name}: {identifier}")
        if not separator or not value.strip() or name in fields:
            raise PackError(f"Missing or duplicate transformation field {name}: {identifier}")
        fields[name] = value.strip()
    if fields.keys() != set(_TRANSFORMATION_FIELDS):
        missing = set(_TRANSFORMATION_FIELDS) - fields.keys()
        raise PackError(f"Missing transformation fields {', '.join(sorted(missing))}: {identifier}")
    if fields["Value treatment"] not in _VALUE_TREATMENTS:
        raise PackError(f"Unknown value treatment: {identifier}")
    return fields


def render_notice_index(staged: Path, manifest: Manifest) -> bytes:
    """Render original-source links and pointers to the unchanged local notices.

    The manifest must have passed v1 validation. This checks the actual notice
    and transformation record bytes, not legal authority, scientific correctness
    or online source availability.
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
        "The transformation section explains what was changed or preserved in each prepared dataset.",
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
    lines.extend(["# Prepared resources and transformations", ""])
    for resource in sorted(manifest["resources"], key=lambda item: item["id"]):
        fields = _transformation(staged, manifest, resource)
        conversion = resource["conversion"]
        verification = resource["verification"]
        lines.extend(
            [
                f"## {resource['id']}",
                "",
                f"- Prepared file: [{resource['path']}](<{resource['path']}>)",
                f"- Prepared file SHA-256: `{manifest['files'][resource['path']]['sha256']}`",
                f"- Source IDs: {', '.join(resource['source_ids'])}",
                f"- Source locator: {_one_line(resource['locator'])}",
                f"- Method: {_one_line(conversion['method'])}",
                f"- Preparation tool and version: {_one_line(conversion['tool'])} / {_one_line(conversion['version'])}",
                *[f"- {name}: {_one_line(fields[name])}" for name in _TRANSFORMATION_FIELDS],
                f"- Units: {_one_line(resource['units'])}",
                f"- Recorded precision: {_one_line(resource['precision'])}",
                f"- Coverage: {_one_line(resource['coverage'])}",
                f"- Interpolation policy: {_one_line(resource['interpolation'])}",
                f"- Uncertainty: {_one_line(resource['uncertainty'])}",
            ]
        )
        if "crs" in resource:
            lines.append(f"- Prepared CRS: {_one_line(resource['crs'])}")
        if "layer" in resource:
            lines.append(f"- Prepared layer: {_one_line(resource['layer'])}")
        lines.extend(
            [
                f"- Verification status: {_one_line(verification['status'])} ({verification['date']})",
                f"- Verification tolerance: {_one_line(verification['tolerance'])}",
                f"- Known limitations: {_one_line(verification['known_limitations'])}",
                f"- [Full transformation and verification record](<{verification['evidence']}>)",
                "",
            ]
        )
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
