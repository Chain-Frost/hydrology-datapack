"""Public notice packaging checks using invented source metadata only."""

from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pytest

from tools.contract import NOTICE_INDEX, Manifest, PackError, file_digest, json_bytes, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.preparation.gsam_preburst_supplement import stage_supplement
from tools.preparation.source_notices import render_notice_index
from tools.verification.demo_pack import stage_synthetic

TRANSFORMATION = (
    b"## Transformation: synthetic.signal\n\n"
    b"- Preparation steps: Read invented CSV and write JSON.\n"
    b"- Value treatment: unchanged\n"
    b"- Values and precision: Integers copied exactly; no rounding.\n"
    b"- Structure and metadata: Columns represented as arrays.\n"
    b"- Preserved: All source values and row order.\n"
)


def public_stage(staged: Path) -> Manifest:
    stage_synthetic(staged, "0.1.0-synthetic.1")
    path = staged / "manifest.json"
    manifest = parse_manifest(path.read_bytes())
    manifest["pack_version"] = "1.0.0"
    manifest["distribution"] = "public"
    manifest["toolkit_versions"] = ["1.0.0"]
    resource = manifest["resources"][0]
    resource["conversion"]["method"] = "transcription"
    resource["rights"]["status"] = "public-admitted"
    resource["verification"]["status"] = "independently-verified"
    manifest["sources"]["synthetic.samples"]["official_url"] = "https://example.org/original.csv"
    evidence = resource["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION)
    manifest["files"][evidence] = file_digest(staged / evidence)
    path.write_bytes(json_bytes(manifest))
    return parse_manifest(path.read_bytes())


def bind_notice(staged: Path, manifest: Manifest, content: bytes) -> None:
    path = staged / NOTICE_INDEX
    path.write_bytes(content)
    manifest["files"][NOTICE_INDEX] = file_digest(path)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))


def test_public_profile_delivers_original_links_and_notices(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    source = manifest["sources"]["synthetic.samples"]
    original = (staged / source["notice"]).read_bytes()
    index = render_notice_index(staged, manifest)
    assert b"https://example.org/original.csv" in index
    assert b"Original copyright, licence and disclaimer" in index
    assert source["notice"].encode() in index
    assert source["original_name"].encode() in index
    assert source["sha256"].encode() in index
    assert b"resources/signal.json" in index
    assert b"CSV rows 2" in index
    assert b"Value treatment: unchanged" in index
    assert b"Integers copied exactly; no rounding." in index
    assert b"Columns represented as arrays." in index
    assert b"All source values and row order." in index
    assert b"Full transformation and verification record" in index
    assert b"Verification tolerance:" in index
    assert render_notice_index(staged, manifest) == index
    bind_notice(staged, manifest, index)
    archive, _ = build_pack(staged, tmp_path / "release")
    with ZipFile(archive) as bundle:
        assert bundle.read(NOTICE_INDEX) == index
        assert bundle.read(source["notice"]) == original


def test_public_profile_refuses_missing_or_stale_links(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    with pytest.raises(PackError, match="Public notice index"):
        build_pack(staged, tmp_path / "release")
    index = render_notice_index(staged, manifest)
    bind_notice(staged, manifest, index)
    manifest["sources"]["synthetic.samples"]["official_url"] = "https://example.org/other.csv"
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="Public notice index"):
        build_pack(staged, tmp_path / "release")
    assert not (tmp_path / "release").exists()


def test_public_profile_refuses_empty_or_changed_notice(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    notice = manifest["sources"]["synthetic.samples"]["notice"]
    path = staged / notice
    path.write_bytes(b" ")
    with pytest.raises(PackError):
        render_notice_index(staged, manifest)
    manifest["files"][notice] = file_digest(path)
    with pytest.raises(PackError, match="Missing original copyright"):
        render_notice_index(staged, manifest)


@pytest.mark.parametrize(
    ("data", "match"),
    [
        (b"# No transformation record\n", "exactly one transformation record"),
        (TRANSFORMATION.replace(b"- Preserved: All source values and row order.\n", b""), "Missing transformation"),
        (TRANSFORMATION.replace(b"Value treatment: unchanged", b"Value treatment: inferred"), "Unknown value"),
        (TRANSFORMATION + b"- Value treatment: changed\n", "duplicate transformation field"),
        (TRANSFORMATION + TRANSFORMATION, "exactly one transformation record"),
        (TRANSFORMATION + b" - Value treatment: changed\n", "duplicate transformation field"),
        (TRANSFORMATION + b"\t* Value treatment: changed\n", "Unsupported transformation field"),
        (TRANSFORMATION + b"+ Value treatment: changed\n", "duplicate transformation field"),
        (TRANSFORMATION + b"1. Value treatment: changed\n", "Unsupported transformation field"),
        (TRANSFORMATION + b"- **Value treatment:** changed\n", "Unknown transformation field"),
        (TRANSFORMATION + b"## Transformation: synthetic.signal ##\n", "exactly one transformation record"),
        (TRANSFORMATION + b" ##\tTransformation: synthetic.signal\n", "exactly one transformation record"),
        (TRANSFORMATION + b"Transformation: synthetic.signal\n---\n", "Malformed transformation heading"),
        (TRANSFORMATION + b"### Transformation: synthetic.signal\n", "Malformed transformation heading"),
        (TRANSFORMATION.replace(b"Columns represented as arrays.", b""), "Missing or duplicate transformation"),
        (TRANSFORMATION + b"   +\tValue treatment : changed\n", "duplicate transformation field"),
        (TRANSFORMATION + b"* Value treatment: unchanged\n", "duplicate transformation field"),
        (
            TRANSFORMATION
            + TRANSFORMATION.replace(b"## Transformation: synthetic.signal", b"## Transformation: synthetic.signal ##"),
            "exactly one transformation record",
        ),
        (
            TRANSFORMATION + b"   ##\tTransformation:\tsynthetic.signal ###\t\n",
            "exactly one transformation record",
        ),
    ],
)
def test_public_profile_refuses_incomplete_transformation(tmp_path: Path, data: bytes, match: str) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(data)
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match=match):
        build_pack(staged, tmp_path / "release")
    assert not (tmp_path / "release").exists()


@pytest.mark.parametrize(
    "line",
    [
        b"    - Value treatment: changed\n",
        b"\t- Value treatment: changed\n",
        b"1. Value treatment: changed\n",
        b"> - Value treatment: changed\n",
        b"- **Value treatment:** changed\n",
        b"- Value treatment changed\n",
        b"- Unexpected field: changed\n",
        b"  continuation contradicting the recorded value treatment\n",
        b"### Other fields\n- Value treatment: changed\n",
        b"```markdown\n- Value treatment: changed\n```\n",
        b"## Transformation: synthetic.signal trailing-text\n",
        b"## Transformation: synthetic.signal##\n",
        b"### Transformation: synthetic.signal\n",
        b"    ## Transformation: synthetic.signal\n",
        b"> ## Transformation: synthetic.signal\n",
        b"Transformation: synthetic.signal\n-------------------------------\n",
        b"## **Transformation:** synthetic.signal\n",
        b"## Transformation:\n",
    ],
)
def test_public_profile_rejects_unsupported_or_malformed_record_lines(tmp_path: Path, line: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION + line)
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="[Tt]ransformation"):
        build_pack(staged, tmp_path / "release")
    assert not (tmp_path / "release").exists()


@pytest.mark.parametrize("fence", [b"```", b"~~~"])
def test_public_profile_rejects_records_in_code_examples(tmp_path: Path, fence: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(fence + b"markdown\n" + TRANSFORMATION + fence + b"\n")
    manifest["files"][evidence] = file_digest(staged / evidence)
    with pytest.raises(PackError, match="code fence"):
        render_notice_index(staged, manifest)


@pytest.mark.parametrize(
    "heading",
    [
        b"## Transformation&#58; synthetic.signal",
        b"## Transformation&#x3a; synthetic.signal",
        b"## Transformation&colon; synthetic.signal",
        b"## <span>Transformation</span>: synthetic.signal",
        b"## Trans**formation**: synthetic.signal",
        b"## Trans_formation_: synthetic.signal",
        b"## [Transformation](#record): synthetic.signal",
        b"## &#84;ransformation: synthetic.signal",
    ],
)
def test_public_build_refuses_rendered_heading_aliases(tmp_path: Path, heading: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    bind_notice(staged, manifest, render_notice_index(staged, manifest))
    evidence = manifest["resources"][0]["verification"]["evidence"]
    conflicting = TRANSFORMATION.replace(b"## Transformation: synthetic.signal", heading).replace(
        b"Value treatment: unchanged", b"Value treatment: changed"
    )
    (staged / evidence).write_bytes(TRANSFORMATION + conflicting)
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="[Tt]ransformation"):
        build_pack(staged, tmp_path / "release")
    assert not (tmp_path / "release").exists()


def test_transformation_field_cannot_be_hidden_after_section_boundary(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION + b"## Other evidence\n\n- Value treatment: changed\n")
    manifest["files"][evidence] = file_digest(staged / evidence)
    with pytest.raises(PackError, match="Transformation field outside a record"):
        render_notice_index(staged, manifest)


@pytest.mark.parametrize(
    "field",
    [
        b"- **Value treatment:** changed",
        b"- **Value treatment**: changed",
        b"- Val**ue** treat_ment: changed",
        b"- `Value treatment`: changed",
        b"- ~~Value treatment~~: changed",
        b"- <span>Value treatment:</span> changed",
        b"- Value treatm<span>e</span>nt: changed",
        b"- Val<!-- x -->ue treatment: changed",
        b"- Value<br>treatment: changed",
        b"- Value treatm&#101;nt: changed",
        b"- Value treatment&#58; changed",
        b"- Value&nbsp;treatment: changed",
        b"- [Value treatment](https://example.org/evidence): changed",
        b"- [Value treatment](https://example.org/a(b)c): changed",
        b"- [Value treatment:](https://example.org/a(b)c) changed",
        b"- Val[ue](https://example.org/a(b(c))d) treatment: changed",
        b"- [Value treatment][evidence]: changed",
        b"  1. **Value treatment:** changed",
        b"> - **Value treatment:** changed",
        b"    - **Value treatment:** changed",
        b"**Value treatment:** changed",
        b"Value\ntreatment: changed",
        b"- **Value\n  treatment:** changed",
        b"> - **Value\n>   treatment:** changed",
        b"| Value treatment | changed |",
        b"| **Value treatment:** | changed |",
        b"<table><tr><th>Value treatment</th><td>changed</td></tr></table>",
        b"<dl><dt>Value treatment</dt><dd>changed</dd></dl>",
        b"## Value treatment: changed",
        b"```text\n- **Value treatment:** changed\n```",
    ],
)
def test_public_build_refuses_orphaned_reserved_field_aliases(tmp_path: Path, field: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    bind_notice(staged, manifest, render_notice_index(staged, manifest))
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION + b"## Detailed verification\n\n" + field + b"\n")
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="Transformation (field outside a record|record inside a code fence)"):
        build_pack(staged, tmp_path / "release")
    assert not (tmp_path / "release").exists()


@pytest.mark.parametrize(
    "label",
    [b"Preparation steps", b"Value treatment", b"Values and precision", b"Structure and metadata", b"Preserved"],
)
def test_all_reserved_labels_refuse_aliases_after_boundary(tmp_path: Path, label: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION + b"## Detailed verification\n\n- **" + label + b":** conflicting\n")
    manifest["files"][evidence] = file_digest(staged / evidence)
    with pytest.raises(PackError, match="Transformation field outside a record"):
        render_notice_index(staged, manifest)


@pytest.mark.parametrize(
    "label",
    [b"Preparation steps", b"Value treatment", b"Values and precision", b"Structure and metadata", b"Preserved"],
)
@pytest.mark.parametrize(
    "first, continuation",
    [(b"> - ", b">   "), (b"> > 1. ", b"> >    "), (b"  > * ", b" > "), (b"\\> - ", b"\\>   ")],
)
def test_quoted_soft_wrapped_reserved_fields_refused(
    tmp_path: Path, label: bytes, first: bytes, continuation: bytes
) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    start, separator, end = label.partition(b" ")
    field = first + b"**" + start + b"\n" + continuation + end + b":** conflicting\n"
    # The one-word label also exercises a soft wrap between the label and colon.
    assert separator or label == b"Preserved"
    (staged / evidence).write_bytes(TRANSFORMATION + b"## Detailed verification\n\n" + field)
    manifest["files"][evidence] = file_digest(staged / evidence)
    with pytest.raises(PackError, match="Transformation field outside a record"):
        render_notice_index(staged, manifest)


def test_narrative_links_after_record_remain_supported(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    expected = render_notice_index(staged, manifest)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    content = TRANSFORMATION + (
        b"## Detailed verification\n\n"
        b"- Comparison: [independent evidence](https://example.org/evidence).\n"
        b"- Exact tolerance: **zero**.\n"
        b"Additional narrative can retain its links and inline formatting.\n"
    )
    (staged / evidence).write_bytes(content)
    manifest["files"][evidence] = file_digest(staged / evidence)
    assert render_notice_index(staged, manifest) == expected
    assert (staged / evidence).read_bytes() == content


@pytest.mark.parametrize("indent, bullet", [(b"", b"- "), (b" ", b"*\t"), (b"   ", b"+  ")])
def test_supported_markdown_forms_preserve_pinned_evidence(tmp_path: Path, indent: bytes, bullet: bytes) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    expected_index = render_notice_index(staged, manifest)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    lines = TRANSFORMATION.splitlines()
    alternative = b"\xef\xbb\xbf" + b"\r\n".join(
        indent + (line + b" ###" if line.startswith(b"## ") else bullet + line[2:]) if line else b"" for line in lines
    )
    alternative += b"\r\n\r\n   ## Detailed verification ##\r\nEvidence narrative may follow here.\r\n"
    (staged / evidence).write_bytes(alternative)
    digest = file_digest(staged / evidence)
    manifest["files"][evidence] = digest
    index = render_notice_index(staged, manifest)
    assert index == expected_index
    assert (staged / evidence).read_bytes() == alternative
    assert file_digest(staged / evidence) == digest
    bind_notice(staged, manifest, index)
    archive, _ = build_pack(staged, tmp_path / "release")
    with ZipFile(archive) as bundle:
        assert bundle.read(evidence) == alternative


def test_transformation_requires_existing_evidence_hash(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION.replace(b"unchanged", b"changed  "))
    with pytest.raises(PackError, match="SHA-256"):
        render_notice_index(staged, manifest)


def test_public_profile_refuses_stale_transformation_summary(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    index = render_notice_index(staged, manifest)
    bind_notice(staged, manifest, index)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    (staged / evidence).write_bytes(TRANSFORMATION.replace(b"Columns represented as arrays.", b"New layout."))
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    with pytest.raises(PackError, match="Public notice index"):
        build_pack(staged, tmp_path / "release")


def test_public_profile_accepts_unambiguous_markdown_variants(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    manifest = public_stage(staged)
    index = render_notice_index(staged, manifest)
    evidence = manifest["resources"][0]["verification"]["evidence"]
    content = TRANSFORMATION.replace(
        b"## Transformation: synthetic.signal", b"##\tTransformation: synthetic.signal ##"
    ).replace(b"- Value treatment:", b" + Value treatment:")
    (staged / evidence).write_bytes(content)
    manifest["files"][evidence] = file_digest(staged / evidence)
    (staged / "manifest.json").write_bytes(json_bytes(manifest))
    assert render_notice_index(staged, manifest) == index


def test_gsam_supplement_rejects_unreviewed_content(tmp_path: Path) -> None:
    donor, media, output = tmp_path / "donor", tmp_path / "media", tmp_path / "result"
    manifest = public_stage(donor)
    manifest.update(distribution="authorised-local", pack_version="1.3.0-local.1")
    manifest["resources"][0]["rights"]["status"] = "authorised-local"
    bind_notice(donor, manifest, render_notice_index(donor, manifest))
    snapshot = {p: p.read_bytes() for p in donor.rglob("*") if p.is_file()}
    tables = media / "temporal_distributions" / "pre_burst_temporal_distributions"
    tables.mkdir(parents=True)
    (media / "readme.txt").write_bytes(b"Invented terms")
    for zone in ("coastal", "inland"):
        (tables / f"pre_burst_{zone}.xls").write_bytes(b"fixture")
    # Even if the workbook replay succeeds, a different public manifest must never escape staging.
    with patch("tools.preparation.gsam_preburst_supplement.verify_profile", return_value=manifest):
        with pytest.raises(PackError, match="reviewed public GSAM manifest"):
            stage_supplement(donor, media, output)
    assert not output.exists()
    assert snapshot == {p: p.read_bytes() for p in donor.rglob("*") if p.is_file()}


def test_gsam_supplement_protects_existing_directories(tmp_path: Path) -> None:
    donor, media = tmp_path / "donor", tmp_path / "media"
    donor.mkdir()
    media.mkdir()
    for destination in (donor, media, donor / "out", media / "out"):
        with pytest.raises(PackError, match="staging destination|outside both"):
            stage_supplement(donor, media, destination)
