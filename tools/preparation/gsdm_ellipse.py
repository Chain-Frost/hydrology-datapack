"""Fit analytic GSDM ellipses to an existing private v1 trace, without re-extraction."""

# NumPy 3.14 wheel stubs expose partly unknown overloads; retain strict value/argument checks.
# pyright: reportUnknownMemberType=false

import argparse
import hashlib
import math
from pathlib import Path
from typing import TypedDict, cast

import numpy as np
from numpy.typing import NDArray

from tools.contract import PackError, json_bytes, read_json, read_limited

TRACE_SCHEMA = "gsdm.spatial-template-v1"
PARAMETRIC_SCHEMA = "gsdm.spatial-template-v2"
ALGORITHM = "centred-scaled weighted conic least squares; radial residuals v1"


class FittedContour(TypedDict):
    """Store a fitted contour with centre and semi-axes in metres."""

    ellipse_id: str
    nominal_area_km2: float | None
    center_x_m: float
    center_y_m: float
    fitted_semi_major_m: float
    fitted_semi_minor_m: float
    major_axis_deg: float


def _object(value: object, keys: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or value.keys() != keys:
        raise PackError("Unexpected or missing trace fields")
    return cast(dict[str, object], value)


def _array(value: object, minimum: int, maximum: int) -> list[object]:
    if not isinstance(value, list):
        raise PackError("Invalid trace array length")
    items = cast(list[object], value)
    if not minimum <= len(items) <= maximum:
        raise PackError("Invalid trace array length")
    return items


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PackError("Expected finite numeric trace coordinate")
    try:
        result = float(value)
    except OverflowError as exc:
        raise PackError("Trace number exceeds binary64 range") from exc
    if not math.isfinite(result):
        raise PackError("Trace number must be finite")
    return result


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise PackError("Expected bounded nonblank trace text")
    return value


def _point(value: object) -> tuple[float, float]:
    x, y = _array(value, 2, 2)
    return _number(x), _number(y)


def _radial_residuals(coordinates: NDArray[np.float64], axes: NDArray[np.float64]) -> tuple[float, float]:
    radius: NDArray[np.float64] = np.linalg.norm(coordinates / axes, axis=1)
    if np.any(radius <= 0) or not np.all(np.isfinite(radius)):
        raise PackError("Invalid radial fit residual")
    residual: NDArray[np.float64] = np.linalg.norm(coordinates * (1 - 1 / radius[:, None]), axis=1)
    return float(np.sqrt(np.mean(residual**2))), float(np.max(residual))


def fit_contour(row: object) -> tuple[FittedContour, dict[str, object]]:
    """Fit an ellipse to one retained GSDM Figure 6 v1 contour.

    Parameters
    ----------
    row : object
        Decoded contour with source identity, nominal area and traced vertices in local metres.

    Returns
    -------
    tuple[FittedContour, dict[str, object]]
        Fitted centre and semi-axes in metres and angle in degrees counterclockwise from local +x,
        with fit and nominal-area calibration diagnostics.

    Notes
    -----
    The arc-length weights exclude the closing chord. Radial distances are approximations.
    See docs/GSDM_ELLIPSE_PREPARATION.md for the fit and qualification criteria.
    """
    fields = _object(row, {"ellipse_id", "nominal_area_km2", "coordinates"})
    identifier = _text(fields["ellipse_id"])
    points = [_point(point) for point in _array(fields["coordinates"], 7, 10001)]
    if points[0] != points[-1]:
        raise PackError("Trace must be explicitly closed")
    values: NDArray[np.float64] = np.asarray(points[:-1], dtype=np.float64)
    if len(set(points[:-1])) < 6:
        raise PackError("Ellipse fit needs six distinct trace samples")
    steps = np.linalg.norm(np.diff(values, axis=0), axis=1)
    if np.any(steps <= 0) or not np.all(np.isfinite(steps)):
        raise PackError("Trace contains repeated or invalid consecutive vertices")
    # Arc-length weights avoid disproportionate influence from densely
    # sampled vector segments. Do not give the label-gap closing chord weight.
    weights: NDArray[np.float64] = np.zeros(len(values), dtype=np.float64)
    weights[:-1] += steps / 2
    weights[1:] += steps / 2
    weights /= np.sum(weights)
    origin = np.sum(values * weights[:, None], axis=0)
    scale = float(np.max(np.linalg.norm(values - origin, axis=1)))
    if not math.isfinite(scale) or scale <= 0:
        raise PackError("Degenerate trace scale")
    uv = (values - origin) / scale
    u, v = uv[:, 0], uv[:, 1]
    design = np.column_stack((u * u, 2 * u * v, v * v, 2 * u, 2 * v))
    w = np.sqrt(weights)
    try:
        coefficients, _, rank, _ = np.linalg.lstsq(design * w[:, None], w, rcond=None)
        if rank != 5:
            raise PackError("Rank-deficient ellipse fit")
        a, b, c, d, e = coefficients
        quadratic: NDArray[np.float64] = np.array([[a, b], [b, c]])
        linear: NDArray[np.float64] = np.array([d, e])
        eigenvalues, vectors = np.linalg.eigh(quadratic)
        if np.any(eigenvalues <= 0):
            raise PackError("Fitted conic is not an ellipse")
        center = -np.linalg.solve(quadratic, linear)
        level = float(1 - linear @ center)
        if level <= 0:
            raise PackError("Invalid ellipse level")
        axes = scale * np.sqrt(level / eigenvalues)
    except np.linalg.LinAlgError as exc:
        raise PackError("Ellipse least-squares fit failed") from exc

    center_m = origin + scale * center
    major, minor = float(axes[0]), float(axes[1])
    direction = vectors[:, 0]
    angle = math.degrees(math.atan2(float(direction[1]), float(direction[0]))) % 180
    fitted_area = math.pi * major * minor / 1e6
    if not math.isfinite(fitted_area) or fitted_area <= 0:
        raise PackError("Invalid fitted area")
    nominal_value = fields["nominal_area_km2"]
    nominal = None if nominal_value is None else _number(nominal_value)
    if nominal is not None and nominal <= 0:
        raise PackError("Nominal area must be positive")
    factor = 1.0 if nominal is None else math.sqrt(nominal / fitted_area)
    local = (values - center_m) @ vectors
    rms, maximum = _radial_residuals(local, axes)
    calibrated_rms, calibrated_max = _radial_residuals(local, axes * factor)
    fitted: FittedContour = {
        "ellipse_id": identifier,
        "nominal_area_km2": nominal,
        "center_x_m": _number(float(center_m[0])),
        "center_y_m": _number(float(center_m[1])),
        "fitted_semi_major_m": _number(major),
        "fitted_semi_minor_m": _number(minor),
        "major_axis_deg": _number(angle),
    }
    receipt: dict[str, object] = {
        "ellipse_id": identifier,
        "point_count": len(values),
        "aspect_ratio": major / minor,
        "fitted_area_km2": fitted_area,
        "nominal_area_km2": nominal,
        "nominal_length_factor": factor,
        "fit_rms_radial_residual_m": rms,
        "fit_max_radial_residual_m": maximum,
        "calibrated_rms_radial_residual_m": calibrated_rms,
        "calibrated_max_radial_residual_m": calibrated_max,
    }
    return fitted, receipt


def prepare(value: object) -> tuple[dict[str, object], dict[str, object]]:
    """Convert only the retained trace, preserving its nominal values and anchor."""
    fields = _object(value, {"schema", "coordinate_units", "anchor_evidence", "contours"})
    if fields["schema"] != TRACE_SCHEMA or fields["coordinate_units"] != "m":
        raise PackError("Expected the metre-based v1 trace")
    contours: list[FittedContour] = []
    evidence: list[dict[str, object]] = []
    for item in _array(fields["contours"], 1, 64):
        fitted, receipt = fit_contour(item)
        contours.append(fitted)
        evidence.append(receipt)
    if len({item["ellipse_id"] for item in contours}) != len(contours):
        raise PackError("Duplicate contour identifiers")
    areas = [
        math.pi * item["fitted_semi_major_m"] * item["fitted_semi_minor_m"] / 1e6
        if item["nominal_area_km2"] is None
        else float(item["nominal_area_km2"])
        for item in contours
    ]
    if any(left >= right for left, right in zip(areas, areas[1:])):
        raise PackError("Calibrated areas must strictly increase")
    payload: dict[str, object] = {
        "schema": PARAMETRIC_SCHEMA,
        "coordinate_units": "m",
        "anchor_evidence": _text(fields["anchor_evidence"]),
        "contours": contours,
    }
    summary: dict[str, object] = {
        "algorithm": ALGORITHM,
        "status": "candidate; verify nesting, fit and projection convergence in Toolkit before admission",
        "contours": evidence,
        "numpy_version": np.__version__,
    }
    return payload, summary


def main() -> None:
    """Run the gsdm ellipse command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--sha256", required=True, help="trusted retained v1 trace digest")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args()
    trace, output, receipt_path = cast(Path, args.trace), cast(Path, args.output), cast(Path, args.receipt)
    if len({trace.resolve(), output.resolve(), receipt_path.resolve()}) != 3:
        raise PackError("Trace, output and receipt paths must be distinct")
    if output.exists() or receipt_path.exists():
        raise PackError("Refuse to overwrite existing preparation evidence")
    source = read_limited(trace, 16 * 1024**2)
    digest = hashlib.sha256(source).hexdigest()
    if digest != args.sha256:
        raise PackError("Trace SHA-256 does not match the reviewed input")
    payload, receipt = prepare(read_json(source))
    data = json_bytes(payload)
    receipt.update({"trace_sha256": digest, "payload_sha256": hashlib.sha256(data).hexdigest()})
    output.write_bytes(data)
    receipt_path.write_bytes(json_bytes(receipt))
    print("Parametric candidate written; retain privately until reviewed and admitted")


if __name__ == "__main__":
    main()
