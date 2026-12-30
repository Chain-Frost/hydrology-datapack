"""Verify synthetic ASCII against independently constructed GeoTIFFs."""

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from tools.verification.verify_grid import main, verify_grid

SOURCE = """ncols 3
nrows 2
xllcorner 100
yllcorner -32
cellsize 0.25
NODATA_value -9999
1.125 -9999 -0.0
-2.75 16 0.125
"""
NATIVE_TRANSFORM = (100, 0.25, 0, -31.5, 0, -0.25)
CRS = "EPSG:4283"


@pytest.fixture
def independent_grid(tmp_path: Path) -> tuple[Path, Path]:
    rio: Any = pytest.importorskip("rasterio")
    np: Any = pytest.importorskip("numpy")
    source = tmp_path / "native.asc"
    source.write_text(SOURCE, encoding="ascii")
    candidate = tmp_path / "candidate.tif"
    with rio.open(
        candidate,
        "w",
        driver="GTiff",
        height=2,
        width=3,
        count=1,
        dtype="float64",
        transform=rio.Affine.from_gdal(*NATIVE_TRANSFORM),
        crs=CRS,
        nodata=-9999,
    ) as dataset:
        dataset.write(np.array([[1.125, -9999, -0.0], [-2.75, 16, 0.125]], dtype="float64"), 1)
    return source, candidate


def test_verify_projection_sidecar_and_cli_receipt(
    independent_grid: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    rio: Any = pytest.importorskip("rasterio")
    source, candidate = independent_grid
    projection = source.with_suffix(".prj")
    projection.write_text(rio.crs.CRS.from_string(CRS).to_wkt(version="WKT1_GDAL"), encoding="ascii")
    monkeypatch.setattr(sys, "argv", ["verify_grid", str(source), str(candidate), "--crs", CRS])
    main()
    receipt = json.loads(capsys.readouterr().out)
    assert receipt["native_transform"] == list(NATIVE_TRANSFORM)
    assert receipt["shape"] == [2, 3]
    assert receipt["source_crs_from_sidecar"] == CRS
    assert receipt["source_projection_sha256"] == hashlib.sha256(projection.read_bytes()).hexdigest()
    assert receipt["prepared_sha256"] == hashlib.sha256(candidate.read_bytes()).hexdigest()
    assert receipt["positions_compared"] == 6
    assert receipt["valid_positions"] == 5
    assert receipt["nodata_positions"] == 1


@pytest.mark.parametrize(
    ("modification", "message"),
    [
        ("transform", "registration"),
        ("nodata", "NoData"),
        ("scale", "scale or offset"),
        ("offset", "scale or offset"),
        ("mask", "masks differ"),
        ("zero sign", "parsed values differ"),
        ("source CRS", "CRS differs"),
    ],
)
def test_verify_refuses_changed_grid(independent_grid: tuple[Path, Path], modification: str, message: str) -> None:
    rio: Any = pytest.importorskip("rasterio")
    np: Any = pytest.importorskip("numpy")
    source, candidate = independent_grid
    if modification == "source CRS":
        source.with_suffix(".prj").write_text(
            rio.crs.CRS.from_string("EPSG:4326").to_wkt(version="WKT1_GDAL"), encoding="ascii"
        )
    else:
        with rio.Env(GDAL_TIFF_INTERNAL_MASK="YES"), rio.open(candidate, "r+") as dataset:
            if modification == "transform":
                dataset.transform = rio.Affine.from_gdal(100.125, *NATIVE_TRANSFORM[1:])
            elif modification == "nodata":
                dataset.nodata = -32768
            elif modification == "scale":
                dataset.scales = (2.0,)
            elif modification == "offset":
                dataset.offsets = (1.0,)
            elif modification == "mask":
                dataset.write_mask(np.full((2, 3), 255, dtype="uint8"))
            else:
                dataset.write(np.array([[0.0]], dtype="float64"), 1, window=((0, 1), (2, 3)))
    with pytest.raises(ValueError, match=message):
        verify_grid(source, candidate, crs=CRS)
