"""Public notice packaging checks using invented source metadata only."""

from pathlib import Path
from zipfile import ZipFile

import pytest

from tools.contract import NOTICE_INDEX, Manifest, PackError, file_digest, json_bytes, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.preparation.source_notices import render_notice_index
from tools.verification.demo_pack import stage_synthetic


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
