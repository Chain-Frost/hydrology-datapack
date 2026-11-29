"""Analytic reference contours, no BoM numerical data."""

import math
from typing import cast

import pytest

from tools.contract import PackError
from tools.preparation.gsdm_ellipse import PARAMETRIC_SCHEMA, fit_contour, prepare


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
