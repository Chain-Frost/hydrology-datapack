"""Prepare a native ESRI ASCII grid without resampling or float32 downcast.

Development only: rasterio is an optional preparation dependency, never a Toolkit
runtime dependency. A successful round trip is not independent scientific review.
"""

import argparse
import hashlib
import json
import math
import shutil
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from importlib import import_module
from pathlib import Path
from typing import Any, TextIO


@dataclass(frozen=True)
class GridHeader:
    """Describe native cell registration, dimensions and NoData."""

    ncols: int
    nrows: int
    x_origin: float
    y_origin: float
    origin_is_center: bool
    cellsize: float
    nodata: float

    @property
    def west(self) -> float:
        """Return the west edge in native coordinate units."""
        return self.x_origin - self.cellsize / 2 if self.origin_is_center else self.x_origin

    @property
    def north(self) -> float:
        """Return the north edge in native coordinate units."""
        bottom = self.y_origin - self.cellsize / 2 if self.origin_is_center else self.y_origin
        return bottom + self.nrows * self.cellsize


def _finite(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("Non-finite grid value or header")
    return value


def read_header(stream: TextIO) -> GridHeader:
    """Read the six required fields of the supported native ASCII format."""
    fields: dict[str, str] = {}
    for _ in range(6):
        parts = stream.readline().split()
        if len(parts) != 2 or parts[0].lower() in fields:
            raise ValueError("Malformed or duplicate ASCII header field")
        fields[parts[0].lower()] = parts[1]
    common = {"ncols", "nrows", "cellsize", "nodata_value"}
    corner = common | {"xllcorner", "yllcorner"}
    center = common | {"xllcenter", "yllcenter"}
    if fields.keys() not in (corner, center):
        raise ValueError("Unsupported or ambiguous ASCII header")
    is_center = fields.keys() == center
    suffix = "center" if is_center else "corner"
    header = GridHeader(
        int(fields["ncols"]),
        int(fields["nrows"]),
        _finite(fields["xll" + suffix]),
        _finite(fields["yll" + suffix]),
        is_center,
        _finite(fields["cellsize"]),
        _finite(fields["nodata_value"]),
    )
    if header.ncols <= 0 or header.nrows <= 0 or header.cellsize <= 0:
        raise ValueError("Grid dimensions and spacing must be positive")
    east = header.west + header.ncols * header.cellsize
    if not all(math.isfinite(value) for value in (header.west, header.north, east)):
        raise ValueError("Grid extent is not finite")
    if east <= header.west or header.north - header.nrows * header.cellsize >= header.north:
        raise ValueError("Grid extent is not representable")
    return header


def read_rows(stream: TextIO, header: GridHeader) -> Iterator[list[float]]:
    """Yield north-first rows at parsed binary64 precision, refusing malformed data."""
    for index in range(header.nrows):
        tokens = stream.readline().split()
        if len(tokens) != header.ncols:
            raise ValueError(f"Row {index + 1}: expected {header.ncols} values, found {len(tokens)}")
        yield [_finite(token) for token in tokens]
    if any(line.strip() for line in stream):
        raise ValueError("Unexpected data after declared final row")


def sha256(path: Path) -> str:
    """Return the hexadecimal SHA-256 of a source file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare_grid(
    source: Path,
    output_dir: Path,
    *,
    expected_sha256: str,
    crs: str,
    crs_evidence: str,
    rights_evidence: str,
    tile_size: int = 256,
) -> Path:
    """Convert a verified native ESRI ASCII grid to lossless tiled GeoTIFF.

    Parameters
    ----------
    source : Path
        Original ASCII grid, with north-first rows and one NoData value.
    output_dir : Path
        New scratch directory for the TIFF and conversion receipt.
    expected_sha256 : str
        Expected hexadecimal SHA-256 of the original bytes.
    crs : str
        Evidenced CRS to assign to the unchanged native grid.
    crs_evidence : str
        Reference supporting this CRS assignment.
    rights_evidence : str
        Reference to permission for local preparation.
    tile_size : int, optional
        Square tile size in pixels: 128, 256, 512 or 1024.

    Returns
    -------
    Path
        Path to grid.tif with binary64 values, source registration and NoData preserved.

    Raises
    ------
    ValueError
        If input identity, declarations, tile size or the grid format fail validation.
    FileExistsError
        If the output directory already exists.

    Notes
    -----
    Coordinates and cell size retain their original units. See docs/REFERENCE_PREPARATION.md
    for the owner-adopted EPSG:4283 assignment on the listed BoM grids.
    """
    if not all(value.strip() for value in (crs, crs_evidence, rights_evidence)):
        raise ValueError("Explicit CRS, CRS evidence and local-use permission reference are required")
    if tile_size not in (128, 256, 512, 1024):
        raise ValueError("Unsupported tile size")
    if sha256(source) != expected_sha256:
        raise ValueError("Original source SHA-256 mismatch")
    # Dynamic imports keep GIS preparation dependencies optional in the bootstrap.
    rio: Any = import_module("rasterio")
    np: Any = import_module("numpy")
    declared_crs = rio.crs.CRS.from_user_input(crs)
    if not declared_crs:
        raise ValueError("CRS must be explicitly defined")
    output_dir.mkdir()
    target = output_dir / "grid.tif"
    try:
        with source.open(encoding="ascii") as stream:
            header = read_header(stream)
            transform = rio.transform.from_origin(header.west, header.north, header.cellsize, header.cellsize)
            with rio.open(
                target,
                "w",
                driver="GTiff",
                width=header.ncols,
                height=header.nrows,
                count=1,
                dtype="float64",
                crs=declared_crs,
                transform=transform,
                nodata=header.nodata,
                tiled=True,
                blockxsize=tile_size,
                blockysize=tile_size,
                compress="DEFLATE",
                predictor=3,
                BIGTIFF="IF_SAFER",
            ) as dataset:
                for index, row in enumerate(read_rows(stream, header)):
                    dataset.write(np.asarray([row], dtype="float64"), 1, window=((index, index + 1), (0, header.ncols)))

        valid_count = 0
        with source.open(encoding="ascii") as stream, rio.open(target) as dataset:
            if read_header(stream) != header:
                raise ValueError("Source header changed during preparation")
            if (
                dataset.count != 1
                or dataset.dtypes != ("float64",)
                or dataset.shape != (header.nrows, header.ncols)
                or dataset.transform != transform
                or dataset.crs != declared_crs
                or dataset.nodata != header.nodata
            ):
                raise ValueError("Output grid metadata mismatch")
            for index, row in enumerate(read_rows(stream, header)):
                window = ((index, index + 1), (0, header.ncols))
                expected = np.asarray([row], dtype="float64")
                actual = dataset.read(1, window=window)
                valid = expected != header.nodata
                if not np.array_equal(expected.view("uint64"), actual.view("uint64")):
                    raise ValueError(f"Parsed-value mismatch at row {index + 1}")
                if not np.array_equal(dataset.read_masks(1, window=window), valid.astype("uint8") * 255):
                    raise ValueError(f"NoData mask mismatch at row {index + 1}")
                valid_count += int(np.count_nonzero(valid))
        if sha256(source) != expected_sha256:
            raise ValueError("Original source changed during preparation")
        receipt = {
            "status": "local-conversion-only-not-admitted",
            "source_sha256": expected_sha256,
            "output_sha256": sha256(target),
            "output_bytes": target.stat().st_size,
            "header": asdict(header),
            "crs": declared_crs.to_string(),
            "crs_evidence": crs_evidence,
            "rights_evidence": rights_evidence,
            "tool": "tools.preparation.ascii_grid",
            "tool_version": "1",
            "rasterio_version": rio.__version__,
            "gdal_version": rio.__gdal_version__,
            "tile_size": tile_size,
            "compression": "DEFLATE",
            "precision": "parsed IEEE 754 binary64; bitwise round-trip checked",
            "valid_count": valid_count,
            "nodata_count": header.ncols * header.nrows - valid_count,
            "verification": "converter self-check only; independent review required",
        }
        (output_dir / "receipt.json").write_text(
            json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    except BaseException:
        shutil.rmtree(output_dir)
        raise
    return target


def main() -> None:
    """Run the ascii grid command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output_dir", type=Path, help="new authorised scratch directory outside Git")
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--crs", required=True)
    parser.add_argument("--crs-evidence", required=True)
    parser.add_argument("--rights-evidence", required=True)
    parser.add_argument("--tile-size", type=int, choices=(128, 256, 512, 1024), default=256)
    args = parser.parse_args()
    print(
        prepare_grid(
            args.source,
            args.output_dir,
            expected_sha256=args.source_sha256,
            crs=args.crs,
            crs_evidence=args.crs_evidence,
            rights_evidence=args.rights_evidence,
            tile_size=args.tile_size,
        )
    )


if __name__ == "__main__":
    main()
