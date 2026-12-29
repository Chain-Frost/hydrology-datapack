"""Analytic reference contours, no BoM numerical data."""

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import cast

import pytest

from tools.contract import PackError
from tools.preparation.gsdm_ellipse import PARAMETRIC_SCHEMA, fit_contour, main, prepare


def trace(
    name: str = "invented",
    a: float = 1000,
    b: float = 600,
    x: float = 320,
    y: float = -115,
    angle: float = 38,
    nominal: float | None = 1.5,
) -> dict[str, object]:
    theta = math.radians(angle)
    # Nonuniform angular sampling with a deliberate small gap.
    coordinates: list[list[float]] = []
    for index in range(160):
        t = 0.03 + (2 * math.pi - 0.06) * (index / 159) ** 1.5
        u, v = a * math.cos(t), b * math.sin(t)
        coordinates.append(
            [x + u * math.cos(theta) - v * math.sin(theta), y + u * math.sin(theta) + v * math.cos(theta)]
        )
    coordinates.append(coordinates[0])
    return {"ellipse_id": name, "nominal_area_km2": nominal, "coordinates": coordinates}


def test_fit_and_calibration() -> None:
    fitted, receipt = fit_contour(trace())
    assert fitted["center_x_m"] == pytest.approx(320, abs=1e-9)
    assert fitted["center_y_m"] == pytest.approx(-115, abs=1e-9)
    assert fitted["fitted_semi_major_m"] == pytest.approx(1000, rel=1e-12)
    assert fitted["fitted_semi_minor_m"] == pytest.approx(600, rel=1e-12)
    assert fitted["major_axis_deg"] == pytest.approx(38, abs=1e-9)
    assert fitted["nominal_area_km2"] == 1.5
    assert receipt["fit_max_radial_residual_m"] == pytest.approx(0, abs=1e-9)
    assert receipt["nominal_length_factor"] == pytest.approx(math.sqrt(1.5 / (math.pi * 0.6)))


def test_independent_centres_axes_and_null_area() -> None:
    payload, receipt = prepare(
        {
            "schema": "gsdm.spatial-template-v1",
            "coordinate_units": "m",
            "anchor_evidence": "synthetic",
            "contours": [trace(), trace("outer", 2500, 2200, 550, 390, 85, None)],
        }
    )
    assert payload["schema"] == PARAMETRIC_SCHEMA
    rows = cast(list[dict[str, object]], payload["contours"])
    assert rows[1]["center_y_m"] == pytest.approx(390)
    assert rows[1]["major_axis_deg"] == pytest.approx(85)
    assert rows[1]["nominal_area_km2"] is None
    assert len(cast(list[object], receipt["contours"])) == 2


@pytest.mark.parametrize("defect", ["open", "bool", "negative", "collinear"])
def test_bad_trace(defect: str) -> None:
    row = trace()
    coords = cast(list[list[object]], row["coordinates"])
    if defect == "open":
        coords.pop()
    elif defect == "bool":
        coords[3][0] = True
    elif defect == "negative":
        row["nominal_area_km2"] = -1
    else:
        row["coordinates"] = [[i, 0] for i in range(10)] + [[0, 0]]
    with pytest.raises(PackError):
        fit_contour(row)


@pytest.mark.parametrize("nominal", [None, math.pi * 2.4, math.pi * 0.15])
def test_axis_normalisation_and_calibrated_residuals(nominal: float | None) -> None:
    row = trace(x=805_200, y=-4_230_900, angle=-32, nominal=nominal)
    fitted, receipt = fit_contour(row)
    area = math.pi * 0.6
    scale = 1.0 if nominal is None else math.sqrt(nominal / area)
    coordinates = cast(list[list[float]], row["coordinates"])[:-1]
    distances = [math.hypot(x - 805_200, y + 4_230_900) for x, y in coordinates]
    assert fitted["center_x_m"] == pytest.approx(805_200, abs=1e-8)
    assert fitted["center_y_m"] == pytest.approx(-4_230_900, abs=1e-8)
    assert fitted["major_axis_deg"] == pytest.approx(148, abs=1e-8)
    assert receipt["point_count"] == len(coordinates)
    assert receipt["fitted_area_km2"] == pytest.approx(area, rel=1e-10)
    assert receipt["aspect_ratio"] == pytest.approx(5 / 3, rel=1e-10)
    assert receipt["fit_rms_radial_residual_m"] == pytest.approx(0, abs=1e-8)
    assert receipt["nominal_length_factor"] == pytest.approx(scale, rel=1e-10)
    assert receipt["calibrated_rms_radial_residual_m"] == pytest.approx(
        abs(1 - scale) * math.sqrt(math.fsum(distance**2 for distance in distances) / len(distances)),
        abs=1e-8,
    )
    assert receipt["calibrated_max_radial_residual_m"] == pytest.approx(abs(1 - scale) * max(distances), abs=1e-8)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("ellipse_id", " ", "nonblank trace text"),
        ("ellipse_id", "a" * 4097, "nonblank trace text"),
        ("nominal_area_km2", 10**400, "binary64 range"),
        ("nominal_area_km2", math.inf, "must be finite"),
        ("coordinates", None, "array length"),
        ("coordinates", [[0, 0]] * 6, "array length"),
        ("coordinates", [[0, 0]] * 7, "six distinct"),
        ("coordinates", [[0, 0], [0, 0], *[[i, i**2] for i in range(1, 7)], [0, 0]], "repeated"),
    ],
)
def test_invalid_contour_domains(field: str, value: object, message: str) -> None:
    row = trace()
    row[field] = value
    with pytest.raises(PackError, match=message):
        fit_contour(row)


def test_hyperbolic_trace_cannot_be_fitted_as_an_ellipse() -> None:
    # cosh(t)**2 - sinh(t)**2 = 1 defines a hyperbola with an indefinite quadratic form.
    vertices = [[math.cosh(index / 2), math.sinh(index / 2)] for index in range(-4, 5)]
    row = {"ellipse_id": "hyperbola", "nominal_area_km2": None, "coordinates": vertices + vertices[:1]}
    with pytest.raises(PackError, match="not an ellipse"):
        fit_contour(row)


def _trace_document(*contours: dict[str, object]) -> dict[str, object]:
    return {
        "schema": "gsdm.spatial-template-v1",
        "coordinate_units": "m",
        "anchor_evidence": "Invented local origin",
        "contours": list(contours),
    }


@pytest.mark.parametrize(("field", "value"), [("schema", PARAMETRIC_SCHEMA), ("coordinate_units", "km")])
def test_prepare_rejects_other_trace_formats(field: str, value: str) -> None:
    document = _trace_document(trace())
    document[field] = value
    with pytest.raises(PackError, match="metre-based v1"):
        prepare(document)


@pytest.mark.parametrize(
    ("outer", "message"),
    [
        (trace(nominal=2), "Duplicate contour"),
        (trace("second"), "strictly increase"),
        (trace("second", a=600, b=500, nominal=None), "strictly increase"),
    ],
)
def test_prepare_rejects_duplicates_and_nonincreasing_calibrated_areas(outer: dict[str, object], message: str) -> None:
    with pytest.raises(PackError, match=message):
        prepare(_trace_document(trace(), outer))


def test_cli_checks_identity_and_hashes_outputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source, target, receipt_path = (tmp_path / name for name in ("trace.json", "candidate.json", "receipt.json"))
    source.write_text(json.dumps(_trace_document(trace())), encoding="utf-8")
    source_digest = hashlib.sha256(source.read_bytes()).hexdigest()
    args = [
        "gsdm_ellipse",
        str(source),
        "--sha256",
        source_digest,
        "--output",
        str(target),
        "--receipt",
        str(receipt_path),
    ]
    bad_hash_args = args.copy()
    bad_hash_args[3] = "0" * 64
    monkeypatch.setattr(sys, "argv", bad_hash_args)
    with pytest.raises(PackError, match="SHA-256"):
        main()
    assert not target.exists()
    assert not receipt_path.exists()

    alias_args = args.copy()
    alias_args[-1] = str(source)
    monkeypatch.setattr(sys, "argv", alias_args)
    with pytest.raises(PackError, match="distinct"):
        main()
    assert hashlib.sha256(source.read_bytes()).hexdigest() == source_digest

    monkeypatch.setattr(sys, "argv", args)
    main()
    assert json.loads(target.read_bytes())["schema"] == PARAMETRIC_SCHEMA
    receipt = json.loads(receipt_path.read_bytes())
    assert receipt["trace_sha256"] == source_digest
    assert receipt["payload_sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
    with pytest.raises(PackError, match="overwrite"):
        main()
