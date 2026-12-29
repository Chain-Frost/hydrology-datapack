from pathlib import Path

import pytest

from tools.contract import PackError
from tools.preparation.arr_v42 import prepare_arr_pdf


def test_wrong_edition_refused_before_output(tmp_path: Path) -> None:
    source = tmp_path / "wrong.pdf"
    source.write_bytes(b"not the verified publisher source")
    with pytest.raises(PackError, match="verified publisher source"):
        prepare_arr_pdf(source, tmp_path / "candidate")
    assert not (tmp_path / "candidate").exists()


@pytest.mark.parametrize("separator", ["-", "–", "−"])
def test_transcription_preserves_table_axes_and_bounds(separator: str) -> None:
    from tools.preparation import arr_v42

    endpoints = "Table 1.6.1 15 8 7–28 2–15"
    rates = "6.8. References " + " ".join(f"{h} hour 10 (9 {separator} 11)" for h in range(2, 10))
    projections = "Table 1.6.2 SSP1-2.6 SSP2-4.5 SSP3-7.0 SSP5-8.5 " + " ".join(
        f"{i} (0 {separator} 15)" for i in range(1, 13)
    )
    rate_csv, projection_csv = arr_v42._transcriptions(endpoints, projections, rates)  # pyright: ignore[reportPrivateUsage]
    assert rate_csv.decode().splitlines()[1:] == [
        "3600,7,15,28",
        *(f"{h * 3600},9,10,11" for h in range(2, 10)),
        "86400,2,8,15",
    ]
    assert projection_csv.decode().splitlines()[1:] == [
        f"{ssp},{start},{start + 19},0,{4 * i + j},15"
        for i, start in enumerate((2021, 2041, 2081))
        for j, ssp in enumerate(("SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"), 1)
    ]
    for page, paths, rows, reason in (
        ("", projections, rates, "identity"),
        ("Table 1.6.1", projections, rates, "endpoint"),
        (endpoints, projections, rates.split("9 hour")[0], "eight"),
        (endpoints, projections, rates + " 10 hour 8 (7-9)", "eight"),
        (endpoints, projections.replace("SSP3-7.0", ""), rates, "four-pathway"),
        (endpoints, projections + " 5 (4-6)", rates, "four-pathway"),
    ):
        with pytest.raises(PackError, match=reason):
            arr_v42._transcriptions(page, paths, rows)  # pyright: ignore[reportPrivateUsage]
