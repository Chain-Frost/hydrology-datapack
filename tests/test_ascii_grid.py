"""Synthetic checks only; no publisher source is required."""

import io
import json
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

from tools.preparation.ascii_grid import prepare_grid, read_header, read_rows, sha256
from tools.verification.verify_grid import verify_grid

HEADER = "ncols 3\nnrows 2\nxllcorner 100\nyllcorner 10\ncellsize 0.5\nNODATA_value -9999\n"
ROWS = "1.12345678912345 -9999 0\n2.000000000000001 -0.0 6.5\n"


def test_native_header_and_rows() -> None:
    stream = io.StringIO(HEADER + ROWS)
    header = read_header(stream)
    assert (header.west, header.north) == (100, 11)
    assert list(read_rows(stream, header)) == [[1.12345678912345, -9999, 0], [2.000000000000001, -0.0, 6.5]]


def test_center_registration() -> None:
    header = read_header(io.StringIO(HEADER.replace("llcorner", "llcenter")))
    assert (header.west, header.north) == (99.75, 10.75)


@pytest.mark.parametrize(
    "header",
    [
        HEADER.replace("xllcorner", "xllcenter"),
        HEADER.replace("nrows 2", "nrows 0"),
        HEADER.replace("cellsize 0.5", "cellsize nan"),
        HEADER.replace("NODATA_value -9999", "cellsize 1"),
    ],
)
def test_bad_header(header: str) -> None:
    with pytest.raises(ValueError):
        read_header(io.StringIO(header))


@pytest.mark.parametrize("rows", ["1 2\n", "1 2 3\n1 2 inf\n", ROWS + "1 2 3\n", "1 2 3\n"])
def test_bad_rows(rows: str) -> None:
    stream = io.StringIO(HEADER + rows)
    with pytest.raises(ValueError):
        list(read_rows(stream, read_header(stream)))


def test_wrong_hash_refused_before_dependency_import(tmp_path: Path) -> None:
    source = tmp_path / "source.asc"
    source.write_text(HEADER + ROWS, encoding="ascii")
    with pytest.raises(ValueError, match="SHA-256"):
        prepare_grid(
            source,
            tmp_path / "out",
            expected_sha256="0" * 64,
            crs="EPSG:4326",
            crs_evidence="invented fixture",
            rights_evidence="invented fixture",
        )
    assert not (tmp_path / "out").exists()


def test_float64_roundtrip_and_cleanup(tmp_path: Path) -> None:
    pytest.importorskip("rasterio")
    source = tmp_path / "source.asc"
    source.write_text(HEADER + ROWS, encoding="ascii")
    output_dir = tmp_path / "out"

    def prepare() -> Path:
        return prepare_grid(
            source,
            output_dir,
            expected_sha256=sha256(source),
            crs="EPSG:4326",
            crs_evidence="invented fixture",
            rights_evidence="invented fixture",
        )

    target = prepare()
    rio: Any = import_module("rasterio")
    with rio.open(target) as dataset:
        assert dataset.dtypes == ("float64",)
        assert dataset.crs.to_epsg() == 4326
        assert dataset.xy(0, 0) == (100.25, 10.75)
        assert dataset.xy(1, 2) == (101.25, 10.25)
        assert dataset.read(1).tolist() == [
            [1.12345678912345, -9999, 0],
            [2.000000000000001, -0.0, 6.5],
        ]
        assert dataset.read_masks(1).tolist() == [[255, 0, 255], [255, 255, 255]]
    receipt = json.loads((output_dir / "receipt.json").read_text(encoding="utf-8"))
    assert receipt["valid_count"] == 5
    assert receipt["nodata_count"] == 1
    assert receipt["output_sha256"] == sha256(target)
    with pytest.raises(FileExistsError):
        prepare()
    assert target.exists()
    source.write_text(HEADER + "1 2\n", encoding="ascii")
    output_dir = tmp_path / "bad"
    with pytest.raises(ValueError, match="Row 1"):
        prepare()
    assert not output_dir.exists()


def test_multitile_grid_against_gdal_ascii_reader(tmp_path: Path) -> None:
    pytest.importorskip("rasterio")
    rio: Any = import_module("rasterio")
    np: Any = import_module("numpy")
    cols, rows = 257, 129
    source = tmp_path / "source.asc"
    with source.open("w", encoding="ascii") as stream:
        stream.write(
            f"ncols {cols}\nnrows {rows}\nxllcenter 120.125\nyllcenter -20.125\ncellsize 0.25\nNODATA_value -9999\n"
        )
        for row in range(rows):
            values = [
                "-9999" if (index := row * cols + col) % 17 == 0 else format(index / 7, ".17g") for col in range(cols)
            ]
            stream.write(" ".join(values) + "\n")
    target = prepare_grid(
        source,
        tmp_path / "out",
        expected_sha256=sha256(source),
        crs="EPSG:4326",
        crs_evidence="invented fixture",
        rights_evidence="invented fixture",
        tile_size=128,
    )
    # Independent parsing path: GDAL's ASCII driver with explicit Float64.
    with rio.Env(AAIGRID_DATATYPE="Float64"), rio.open(source) as original, rio.open(target) as prepared:
        assert original.dtypes == prepared.dtypes == ("float64",)
        assert original.transform == prepared.transform
        assert original.shape == prepared.shape
        assert np.array_equal(original.read(1).view("uint64"), prepared.read(1).view("uint64"))
        assert np.array_equal(original.read_masks(1), prepared.read_masks(1))
        window = ((126, 129), (126, 130))
        assert np.array_equal(original.read(1, window=window), prepared.read(1, window=window))

    receipt = verify_grid(source, target, crs="EPSG:4326")
    assert receipt["positions_compared"] == cols * rows
    assert receipt["nodata_positions"] == (cols * rows - 1) // 17 + 1
    assert receipt["prepared_sha256"] == sha256(target)
    with pytest.raises(ValueError, match="CRS"):
        verify_grid(source, target, crs="EPSG:4283")
    with rio.open(target, "r+") as prepared:
        prepared.write(np.array([[0.0]], dtype="float64"), 1, window=((0, 1), (0, 1)))
    with pytest.raises(ValueError, match="parsed values"):
        verify_grid(source, target, crs="EPSG:4326")

    with rio.Env(GDAL_TIFF_INTERNAL_MASK="NO"), rio.open(target, "r+") as prepared:
        prepared.write_mask(np.full((rows, cols), 255, dtype="uint8"))
    assert target.with_suffix(".tif.msk").is_file()
    with pytest.raises(ValueError, match="external files"):
        verify_grid(source, target, crs="EPSG:4326")


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("ncols 3", "ncols 0", "positive"),
        ("cellsize 0.5", "cellsize -1", "positive"),
        ("ncols 3", "ncols 3.0", "invalid literal"),
        ("xllcorner 100", "xllcorner 1e20", "not representable"),
        ("yllcorner 10", "yllcorner 1e20", "not representable"),
        ("cellsize 0.5", "cellsize 1e308", "extent is not finite"),
    ],
)
def test_header_refuses_invalid_dimensions_and_extent(old: str, new: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        read_header(io.StringIO(HEADER.replace(old, new)))


@pytest.mark.parametrize(
    ("bad_option", "message"),
    [
        ({"crs": " "}, "Explicit CRS"),
        ({"crs_evidence": ""}, "Explicit CRS"),
        ({"rights_evidence": "\t"}, "Explicit CRS"),
        ({"tile_size": 64}, "Unsupported tile size"),
    ],
)
def test_prepare_requires_evidence_and_supported_tiling(
    tmp_path: Path, bad_option: dict[str, Any], message: str
) -> None:
    source = tmp_path / "source.asc"
    source.write_text(HEADER + ROWS, encoding="ascii")
    output_dir = tmp_path / "out"
    options: dict[str, Any] = {
        "expected_sha256": sha256(source),
        "crs": "EPSG:4283",
        "crs_evidence": "Invented",
        "rights_evidence": "Invented",
    }
    with pytest.raises(ValueError, match=message):
        prepare_grid(source, output_dir, **(options | bad_option))
    assert not output_dir.exists()
