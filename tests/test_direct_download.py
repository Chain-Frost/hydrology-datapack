"""Verify direct-download layout without a real data dependency."""

from pathlib import Path
from zipfile import ZipFile

import pytest

from tools.contract import PackError, parse_manifest
from tools.preparation.direct_download import prepare, write_direct
from tools.verification.demo_pack import stage_synthetic

VIEWER = b"""<qgis>
<maplayer><id>A</id><datasource>./profiles/complete/resources/signal.json</datasource></maplayer>
<layer-tree-layer id="A" source="./profiles/complete/resources/signal.json"/>
</qgis>"""


def test_direct_extraction(tmp_path: Path) -> None:
    staged = tmp_path / "profile"
    stage_synthetic(staged, "0.1.0-synthetic.1")
    manifest = parse_manifest((staged / "manifest.json").read_bytes())
    first, second = tmp_path / "a.zip", tmp_path / "b.zip"
    for target in (first, second):
        write_direct(target, staged, manifest, VIEWER)
    assert first.read_bytes() == second.read_bytes()
    with ZipFile(first) as archive:
        expected = {"manifest.json", *manifest["files"]}
        assert sorted(archive.namelist()) == sorted(
            ["README.txt", "pmp-gis.qgs", *(f"profiles/complete/{path}" for path in expected)]
        )
        assert archive.read("pmp-gis.qgs") == VIEWER
        for name in expected:
            assert archive.read("profiles/complete/" + name) == (staged / name).read_bytes()


def test_direct_rejects_broken_project_or_changed_data(tmp_path: Path) -> None:
    staged = tmp_path / "profile"
    stage_synthetic(staged, "0.1.0-synthetic.1")
    manifest = parse_manifest((staged / "manifest.json").read_bytes())
    for count in (1, 2):
        with pytest.raises(PackError, match="QGIS"):
            write_direct(tmp_path / f"{count}.zip", staged, manifest, VIEWER.replace(b"signal", b"missing", count))
    (staged / "resources/signal.json").write_bytes(b"changed")
    with pytest.raises(PackError, match="SHA-256"):
        write_direct(tmp_path / "modified.zip", staged, manifest, VIEWER)


def test_wrong_donor_leaves_no_assets(tmp_path: Path) -> None:
    source, output = tmp_path / "source.zip", tmp_path / "release"
    source.write_bytes(b"unverified")
    with pytest.raises(PackError, match="SHA-256"):
        prepare(source, output)
    assert not output.exists()
    output.mkdir()
    with pytest.raises(PackError, match="new staging"):
        prepare(source, output)
