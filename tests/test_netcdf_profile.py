"""Exercise the spatial NetCDF transport with a synthetic fixture."""

from pathlib import Path

import pytest

from tools.contract import PackError, file_digest, json_bytes, parse_index, parse_manifest
from tools.preparation.build_pack import build_pack
from tools.verification.demo_pack import TOOLKIT_VERSION, stage_synthetic
from tools.verification.reference_install import install, verify_installed


def test_netcdf_profile_round_trip(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, "0.1.0-synthetic.1")
    manifest_path = staged / "manifest.json"
    manifest = parse_manifest(manifest_path.read_bytes())
    manifest["profile"] = "synthetic-ifd"
    item = manifest["resources"][0]
    old_path = item["path"]
    del manifest["files"][old_path]
    (staged / old_path).unlink()
    item.update(path="resources/depths.nc", format="netcdf", schema="synthetic.depths-v1")
    data = b"CDF\x01" + bytes(28)
    (staged / item["path"]).write_bytes(data)
    manifest["files"][item["path"]] = file_digest(staged / item["path"])

    with pytest.raises(PackError, match="Missing CRS"):
        parse_manifest(json_bytes(manifest))
    item["crs"] = "EPSG:4283"
    item["path"] = "resources/depths.tif"
    with pytest.raises(PackError, match="does not match the resource format"):
        parse_manifest(json_bytes(manifest))
    item["path"] = "resources/depths.nc"
    manifest_path.write_bytes(json_bytes(manifest))

    archive, index = build_pack(staged, tmp_path / "release")
    installed = install(index, archive, tmp_path / "data", TOOLKIT_VERSION)
    assert verify_installed(installed, parse_index(index.read_bytes()), TOOLKIT_VERSION) == manifest
    assert (installed / item["path"]).read_bytes() == data
