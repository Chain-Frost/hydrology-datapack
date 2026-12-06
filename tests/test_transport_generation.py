"""Strict generation selection for renamed distribution assets, using only synthetic data."""

from pathlib import Path

import pytest

from tools.contract import PackError, asset_name, file_digest, json_bytes, parse_index, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.verification.demo_pack import stage_synthetic
from tools.verification.reference_install import install, verify_installed

VERSION = "0.1.0-synthetic.1"


def test_v2_roundtrip(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    archive, index_path = build_pack(staged, tmp_path / "release")
    repeat_archive, repeat_index = build_pack(staged, tmp_path / "repeat")
    assert archive.name == f"hydrology-datapack-{VERSION}-core.zip"
    assert index_path.name == f"hydrology-datapack-{VERSION}-core.index.json"
    assert file_digest(archive) == file_digest(repeat_archive)
    assert index_path.read_bytes() == repeat_index.read_bytes()
    index = parse_index(index_path.read_bytes())
    assert index["schema_version"] == 2
    installed = install(index_path, archive, tmp_path / "data")
    assert verify_installed(installed, index)["schema_version"] == 2
    assert file_digest(installed / "resources/signal.json") == file_digest(staged / "resources/signal.json")


@pytest.mark.parametrize("generation", [0, 1, 3, 1.0, 2.0, True, "2", None])
def test_unsupported_generation_tokens(tmp_path: Path, generation: object) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    manifest = parse_manifest((staged / "manifest.json").read_bytes())
    archive, index_path = build_pack(staged, tmp_path / "release")
    index = parse_index(index_path.read_bytes())
    for value, parse in ((dict(manifest), parse_manifest), (dict(index), parse_index)):
        value["schema_version"] = generation
        with pytest.raises(PackError, match="schema.version"):
            parse(json_bytes(value))
    assert archive.exists()


def test_v2_rejects_old_prefix_and_wrong_profile(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    _, index_path = build_pack(staged, tmp_path / "release")
    index = parse_index(index_path.read_bytes())
    index["asset"]["name"] = f"pmp-datapack-{VERSION}-core.zip"
    with pytest.raises(PackError, match="name"):
        parse_index(json_bytes(index))
    index["asset"]["name"] = asset_name(VERSION, "wrong")
    with pytest.raises(PackError, match="pinned version and profile"):
        parse_index(json_bytes(index))
