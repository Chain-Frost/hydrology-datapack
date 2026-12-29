"""Compare a prepared GeoTIFF with GDAL's independent Float64 ASCII parser."""

import argparse
import json
from importlib import import_module
from pathlib import Path
from typing import Any

from tools.preparation.ascii_grid import sha256


def verify_grid(source: Path, prepared: Path, *, crs: str) -> dict[str, object]:
    """Compare a prepared GeoTIFF against its source ASCII grid.

    Parameters
    ----------
    source : Path
        Original ASCII grid with north-first rows.
    prepared : Path
        Prepared GeoTIFF to compare.
    crs : str
        Expected assigned CRS for the prepared grid.

    Returns
    -------
    dict[str, object]
        Verification receipt for native registration, source cells and NoData.
    """
    rio: Any = import_module("rasterio")
    np: Any = import_module("numpy")
    expected_crs = rio.crs.CRS.from_user_input(crs)
    if not expected_crs:
        raise ValueError("An evidenced CRS is required")

    source_digest, prepared_digest = sha256(source), sha256(prepared)
    valid = 0
    with (
        rio.Env(AAIGRID_DATATYPE="Float64", GDAL_PAM_ENABLED="NO"),
        rio.open(source, driver="AAIGrid") as original,
        rio.open(prepared, driver="GTiff") as candidate,
    ):
        source_sidecars = [Path(name) for name in original.files if Path(name).resolve() != source.resolve()]
        projection = source.with_suffix(".prj")
        if any(sidecar.resolve() != projection.resolve() for sidecar in source_sidecars):
            raise ValueError("Native ASCII grid depends on files other than its optional projection sidecar")
        projection_digest = sha256(projection) if source_sidecars else None
        if len(candidate.files) != 1:
            raise ValueError("Prepared GeoTIFF depends on external files")
        if (
            original.dtypes != candidate.dtypes
            or candidate.dtypes != ("float64",)
            or original.shape != candidate.shape
            or original.nodata is None
            or original.nodata != candidate.nodata
            or not original.transform.almost_equals(candidate.transform, precision=1e-12)
        ):
            raise ValueError("GDAL grid shape, registration, precision or NoData differs")
        if (original.crs and original.crs != expected_crs) or candidate.crs != expected_crs:
            raise ValueError("Grid CRS differs from the independently evidenced CRS")
        if candidate.scales != (1.0,) or candidate.offsets != (0.0,):
            raise ValueError("Prepared grid applies a scale or offset")

        for row in range(0, original.height, 128):
            window = ((row, min(row + 128, original.height)), (0, original.width))
            source_values = original.read(1, window=window)
            prepared_values = candidate.read(1, window=window)
            if not np.array_equal(source_values.view("uint64"), prepared_values.view("uint64")):
                raise ValueError(f"GDAL parsed values differ in the window starting at row {row + 1}")
            source_mask = original.read_masks(1, window=window)
            if not np.array_equal(source_mask, candidate.read_masks(1, window=window)):
                raise ValueError(f"GDAL masks differ in the window starting at row {row + 1}")
            valid += int(np.count_nonzero(source_mask))

        positions = int(original.height) * int(original.width)
        result: dict[str, object] = {
            "source_sha256": source_digest,
            "prepared_sha256": prepared_digest,
            "gdal_version": rio.__gdal_version__,
            "source_driver": original.driver,
            "shape": original.shape,
            "native_transform": original.transform.to_gdal(),
            "source_crs_from_sidecar": original.crs.to_string() if original.crs else None,
            "source_projection_sha256": projection_digest,
            "prepared_crs": candidate.crs.to_string(),
            "positions_compared": positions,
            "valid_positions": valid,
            "nodata_positions": positions - valid,
            "value_comparison": "bitwise parsed Float64",
            "mask_comparison": "exact GDAL mask bytes",
            "transform_absolute_tolerance": 1e-12,
        }
    if (sha256(source), sha256(prepared)) != (source_digest, prepared_digest):
        raise ValueError("Source or prepared bytes changed during verification")
    if projection_digest is not None and sha256(projection) != projection_digest:
        raise ValueError("Native projection sidecar changed during verification")
    return result


def main() -> None:
    """Run the verify grid command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("--crs", required=True, help="CRS established by separate source evidence")
    args = parser.parse_args()
    print(json.dumps(verify_grid(args.source, args.prepared, crs=args.crs), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
