"""Strict generation selection for renamed distribution assets, using only synthetic data."""

from pathlib import Path

import pytest

from tools.contract import PackError, asset_name, file_digest, json_bytes, parse_index, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.verification.demo_pack import stage_synthetic
from tools.verification.reference_install import install, verify_installed

VERSION = "0.1.0-synthetic.1"


@pytest.mark.parametrize(("generation", "prefix"), [(1, "pmp-datapack"), (2, "hydrology-datapack")])
def test_generation_roundtrip(tmp_path: Path, generation: int, prefix: str) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION, schema_version=generation)
    archive, index_path = build_pack(staged, tmp_path / "release")
    repeat_archive, repeat_index = build_pack(staged, tmp_path / "repeat")
    assert archive.name == f"{prefix}-{VERSION}-core.zip"
    assert index_path.name == f"{prefix}-{VERSION}-core.index.json"
    assert file_digest(archive) == file_digest(repeat_archive)
    assert index_path.read_bytes() == repeat_index.read_bytes()
    index = parse_index(index_path.read_bytes())
    assert index["schema_version"] == generation
    installed = install(index_path, archive, tmp_path / "data")
    assert verify_installed(installed, index)["schema_version"] == generation
    assert file_digest(installed / "resources/signal.json") == file_digest(staged / "resources/signal.json")


@pytest.mark.parametrize("generation", [0, 3, 1.0, 2.0, True, "2", None])
def test_unsupported_generation_tokens(tmp_path: Path, generation: object) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    manifest = parse_manifest((staged / "manifest.json").read_bytes())
    archive, index_path = build_pack(staged, tmp_path / "release")
    index = parse_index(index_path.read_bytes())
    for value, parse in ((dict(manifest), parse_manifest), (dict(index), parse_index)):
        value["schema_version"] = generation
        with pytest.raises(PackError, match="schema_version"):
            parse(json_bytes(value))
    assert archive.exists()


@pytest.mark.parametrize("generation", [1, 2])
def test_cross_generation_prefix_refused(tmp_path: Path, generation: int) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION, schema_version=generation)
    archive, index_path = build_pack(staged, tmp_path / "release")
    index = parse_index(index_path.read_bytes())
    other = 3 - generation
    index["asset"]["name"] = asset_name(VERSION, "core", schema_version=other)
    with pytest.raises(PackError, match="name"):
        parse_index(json_bytes(index))
    index["asset"]["name"] = asset_name(VERSION, "wrong", schema_version=generation)
    with pytest.raises(PackError, match="pinned version and profile"):
        parse_index(json_bytes(index))
    assert archive.exists()


def test_paired_manifest_generation_required(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    archive, index_path = build_pack(staged, tmp_path / "release")
    index = parse_index(index_path.read_bytes())
    index["schema_version"] = 2
    index["asset"]["name"] = asset_name(VERSION, "core", schema_version=2)
    renamed = archive.with_name(index["asset"]["name"])
    archive.rename(renamed)
    index_path.write_bytes(json_bytes(index))
    with pytest.raises(PackError, match="pinned schema_version"):
        install(index_path, renamed, tmp_path / "data")


def test_new_generation_cannot_replace_sealed_identity(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    archive, index_path = build_pack(staged, tmp_path / "legacy")
    root = tmp_path / "data"
    installed = install(index_path, archive, root)
    previous = parse_index(index_path.read_bytes())
    v2_staged = tmp_path / "v2"
    stage_synthetic(v2_staged, VERSION, schema_version=2)
    v2_archive, v2_index = build_pack(v2_staged, tmp_path / "new")
    with pytest.raises(PackError, match="different asset"):
        install(v2_index, v2_archive, root)
    assert verify_installed(installed, previous)["schema_version"] == 1
