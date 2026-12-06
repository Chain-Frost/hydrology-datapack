"""Create a user-facing original-source and copyright index for a prepared profile."""

import argparse
import re
from html.parser import HTMLParser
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
_ATX_HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
_CLOSING_HEADING = re.compile(r"[ \t]+#+[ \t]*$")
_TRANSFORMATION_HEADING = re.compile(r"Transformation:[ \t]+([a-zA-Z0-9][a-zA-Z0-9_.-]*)")
_TRANSFORMATION_MARKER = re.compile(r"\bTransformation[ \t`*_\\]*:", re.IGNORECASE)
_INLINE_HEADING = re.compile(r"[`*_<>\[\]\\]|&(?:#[0-9]+|#[xX][0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);")
_FIELD = re.compile(r" {0,3}[-+*][ \t]+([^:]+):(.*)")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_LINK_LABEL = re.compile(r"!?\[([^\[\]]*)\]")
_LIST_PREFIX = re.compile(r"^(?:[-+*]|[0-9]{1,9}[.)])[ \t]+")
_MARKUP = str.maketrans("", "", "\\`*_~")
_RESERVED_LABELS = {field.casefold() for field in _TRANSFORMATION_FIELDS}
_RESERVED_WORDS = "(?:" + "|".join(r"\s+".join(field.split()) for field in _TRANSFORMATION_FIELDS) + ")"
_FIELD_ALIAS = re.compile(rf"(?<!\w){_RESERVED_WORDS}\s*:", re.IGNORECASE)
_FIELD_CELL = re.compile(rf"\|\s*{_RESERVED_WORDS}\s*(?::[^|\n]*)?\|", re.IGNORECASE)
_FIELD_ALONE = re.compile(
    rf"^[ \t>]*(?:(?:[-+*]|[0-9]{{1,9}}[.)])[ \t]+)?{_RESERVED_WORDS}[ \t]*$", re.IGNORECASE | re.MULTILINE
)


class _EvidenceText(HTMLParser):
    """A conservative visible-text view used only to reject reserved aliases."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"td", "th", "dt", "dd"}:
            self.parts.append("|")
        elif tag in {"br", "p", "div", "li", "tr", "table", "blockquote", "pre", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        self.handle_starttag(tag, [])


def _link_text(text: str) -> str:
    """Discard destinations for alias detection, including nested URL parentheses."""
    match = _LINK_LABEL.search(text)
    while match is not None:
        end = match.end()
        if end < len(text) and text[end] == "(":
            depth, cursor = 1, end + 1
            while cursor < len(text) and depth:
                if text[cursor] == "\\":
                    cursor += 2
                    continue
                if text[cursor] == "(":
                    depth += 1
                elif text[cursor] == ")":
                    depth -= 1
                cursor += 1
            if depth == 0:
                end = cursor
        elif end < len(text) and text[end] == "[":
            close = text.find("]", end + 1)
            if close != -1:
                end = close + 1
        text = text[: match.start()] + match[1] + text[end:]
        match = _LINK_LABEL.search(text)
    return text


def _without_containers(text: str) -> str:
    """Remove quote/list prefixes from every line in the refusal-only view."""
    lines: list[str] = []
    for line in text.splitlines():
        line = line.lstrip()
        while line.startswith(">"):
            line = line[1:].lstrip()
        lines.append(_LIST_PREFIX.sub("", line))
    return "\n".join(lines)


def _reserved_field_alias(line: str) -> bool:
    """Recognise reserved labels only to refuse them outside explicit records.

    This is not a Markdown renderer and never accepts a transformed field.
    Plain prose and ordinary evidence links remain usable after a section
    boundary, but formatting must not conceal a conflicting reserved label.
    """
    visible = _EvidenceText()
    visible.feed(line)
    visible.close()
    text = _without_containers("".join(visible.parts))
    # Inspect displayed labels independently of URL parsing; link destinations
    # may themselves contain nested parentheses or reference-link syntax.
    for label in _LINK_LABEL.finditer(text):
        plain_label = " ".join(label[1].translate(_MARKUP).split()).rstrip(":").casefold()
        if plain_label in _RESERVED_LABELS:
            return True
    text = _link_text(text)
    text = _without_containers(text.translate(_MARKUP))
    return any(pattern.search(text) is not None for pattern in (_FIELD_ALIAS, _FIELD_CELL, _FIELD_ALONE))


def _transformation_records(lines: list[str]) -> dict[str, dict[str, str]]:
    """Parse a deliberately bounded Markdown record grammar without changing bytes.

    Normalise ATX closing markers and ordinary unordered-list syntax before
    checking uniqueness. Inside a record, do not silently skip unsupported
    Markdown, continuation lines or unknown fields: they could contradict the
    machine-readable summary. Put narrative evidence under a separate heading.
    """
    records: dict[str, dict[str, str]] = {}
    current: str | None = None
    fence: str | None = None
    narrative: list[str] = []
    for number, line in enumerate(lines, start=1):
        marker = _TRANSFORMATION_MARKER.search(line)
        fence_match = _FENCE.fullmatch(line)
        if fence is not None:
            if marker or _reserved_field_alias(line):
                raise PackError(f"Transformation record inside a code fence at line {number}")
            narrative.append(line)
            if (
                fence_match
                and fence_match[1][0] == fence[0]
                and len(fence_match[1]) >= len(fence)
                and not fence_match[2].strip()
            ):
                fence = None
            continue
        if fence_match:
            if current is not None or marker:
                raise PackError(f"Unsupported transformation record syntax at line {number}")
            fence = fence_match[1]
            continue

        heading = _ATX_HEADING.fullmatch(line)
        if heading:
            title = _CLOSING_HEADING.sub("", heading[2] or "").strip(" \t")
            if marker:
                record = _TRANSFORMATION_HEADING.fullmatch(title)
                if len(heading[1]) != 2 or record is None:
                    raise PackError(f"Malformed transformation heading at line {number}")
                record_id: str = record.group(1)
                if record_id in records:
                    raise PackError(f"Expected exactly one transformation record: {record_id}")
                records[record_id] = {}
                current = record_id
            elif _INLINE_HEADING.search(title):
                # Inline Markdown/HTML can spell the reserved title differently
                # while rendering identically. Never use it to end a record.
                raise PackError(f"Unsupported inline syntax in transformation evidence heading at line {number}")
            elif _reserved_field_alias(title):
                raise PackError(f"Transformation field outside a record at line {number}")
            elif len(heading[1]) <= 2:
                current = None
            elif current is not None:
                raise PackError(f"Unsupported heading inside transformation record: {current}")
            continue
        if marker:
            raise PackError(f"Malformed transformation heading at line {number}")
        if not line.strip():
            continue

        field = _FIELD.fullmatch(line)
        if current is None:
            if _reserved_field_alias(line):
                raise PackError(f"Transformation field outside a record at line {number}")
            narrative.append(line)
            continue
        if field is None:
            raise PackError(f"Unsupported transformation field syntax at line {number}: {current}")
        name, value = field[1].strip(" \t"), field[2].strip()
        if name not in _TRANSFORMATION_FIELDS:
            raise PackError(f"Unknown transformation field {name}: {current}")
        fields = records[current]
        if not value or name in fields:
            raise PackError(f"Missing or duplicate transformation field {name}: {current}")
        fields[name] = value

    # A soft wrap is still one rendered label. Check the outside-record text as
    # well as each line, without feeding it back into record/value extraction.
    if _reserved_field_alias("\n".join(narrative)):
        raise PackError("Transformation field outside a record in narrative evidence")
    for identifier, fields in records.items():
        missing = set(_TRANSFORMATION_FIELDS) - fields.keys()
        if missing:
            raise PackError(f"Missing transformation fields {', '.join(sorted(missing))}: {identifier}")
        if fields["Value treatment"] not in _VALUE_TREATMENTS:
            raise PackError(f"Unknown value treatment: {identifier}")
    return records


def _transformation(staged: Path, manifest: Manifest, resource: Resource) -> dict[str, str]:
    """Read explicit, independently reviewed descriptions, not inferred changes."""
    identifier = resource["id"]
    data = _read_pinned(staged, manifest, resource["verification"]["evidence"])
    try:
        lines = data.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError as error:
        raise PackError(f"Transformation record must be UTF-8: {identifier}") from error
    records = _transformation_records(lines)
    if identifier not in records:
        raise PackError(f"Expected exactly one transformation record: {identifier}")
    return records[identifier]


def render_notice_index(staged: Path, manifest: Manifest) -> bytes:
    """Render original-source links and pointers to the unchanged local notices.

    The manifest must have passed v2 validation. This checks the actual notice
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
    parser.add_argument("staged", type=Path, help="New staging profile with reviewed source notices and v2 manifest")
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
