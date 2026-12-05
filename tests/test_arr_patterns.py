"""Synthetic source and lossless Parquet checks for ARR pattern intake."""

import io
import zipfile
from pathlib import Path

import pytest

from tools.preparation.arr_patterns import (
    parse_increments,
    parse_stats,
    pattern_table,
    stats_table,
    unpack,
    write_checked,
)


def test_source_columns_and_parquet_roundtrip(tmp_path: Path) -> None:
    source = b"EventID, Duration, TimeStep, Region, AEP, Increments,,,,\n1,10,5,Fictional,frequent,45.25,54.74,,,\n"
    rows = parse_increments(source, "Point", "CS", "Point_CS_Increments.csv")
    assert rows[0]["increments_percent"] == [45.25, 54.74]
    assert rows[0]["aep_category"] == "frequent"
    assert rows[0]["area_km2"] is None
    result = write_checked(pattern_table(rows), tmp_path / "patterns.parquet")
    assert result["rows"] == 1


def test_areal_archive_and_metadata(tmp_path: Path) -> None:
    source = io.BytesIO()
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("Increments.csv", "EventID,Duration,TimeStep,Region,Area,Increments\n1,10,5,X,100,20,80\n")
        archive.writestr(
            "AllStats.csv", "EventID,Duration,TimeStep,Region,Area,Original Burst Depth (mm)\n1,10,5,X,100,5.5\n"
        )
    rows, metadata, evidence = unpack(source.getvalue(), "Areal", "CS")
    assert rows[0]["area_km2"] == 100
    assert evidence["increment_values"] == 2
    assert metadata[0]["source_Original Burst Depth (mm)"] == "5.5"
    assert write_checked(stats_table(metadata), tmp_path / "stats.parquet")["rows"] == 1


def test_stats_retains_source_specific_columns() -> None:
    rows = parse_stats(b"Event ID, Burst duration, Category,,\n123,60,frequent,,\n", "Point", "CS", "AllStats.csv")
    assert rows[0]["source_Event ID"] == "123"
    assert rows[0]["source_Burst duration"] == "60"
    assert rows[0]["source_Category"] == "frequent"


@pytest.mark.parametrize("increments", ["100", "50,,50", "NaN,50", "-1,101"])
def test_reject_invalid_cardinality_or_values(increments: str) -> None:
    source = f"EventID,Duration,TimeStep,Region,AEP,Increments\n1,10,5,X,frequent,{increments}\n".encode()
    with pytest.raises(ValueError):
        parse_increments(source, "Point", "CS", "Increments.csv")


def test_reject_unexpected_archive_member() -> None:
    source = io.BytesIO()
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("../Increments.csv", "fictional")
    with pytest.raises(ValueError, match="Unsafe member"):
        unpack(source.getvalue(), "Point", "CS")
