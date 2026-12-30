"""Reproduce exact ARR v4.2 climate candidates from the verified publisher PDF.

Preparation only. Outputs must stay in authorised custody pending admission.
"""

import argparse
import csv
import hashlib
import io
import re
import shutil
from pathlib import Path
from typing import cast

from pypdf import PdfReader

from tools.contract import PackError, json_bytes, read_limited, require_regular
from tools.preparation.scenario_tables import HEADERS, HORIZONS, SSPS, Kind, prepare_table

SOURCE_SHA256 = "f88aa9cbf5130c3182921f68c33c4817aaed02a465a57949baedf7b6167408e3"
RATES_SHA256 = "fc0cfe84ae1daad8ecc48d3a2a5e185b8d91ff5473dba5b784a7bda7383c3667"
PROJECTIONS_SHA256 = "eca68615c601c4396a3b7006c33fc14a0d02937b450cc91493a14d11e249c76e"


def _csv_bytes(kind: Kind, rows: list[tuple[str, ...]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(HEADERS[kind])
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _transcriptions(endpoints: str, projections: str, rates: str) -> tuple[bytes, bytes]:
    """Use the fixed publisher layout; do not infer a new source edition."""
    if "Table 1.6.1" not in endpoints or "Table 1.6.2" not in projections or "6.8. References" not in rates:
        raise PackError("ARR table page identity does not match")
    number = r"(\d+(?:\.\d+)?)"
    triple = number + r"\s*\(\s*" + number + r"\s*[-–−]\s*" + number + r"\s*\)"
    interior = re.findall(number + r"\s*hour\s+" + triple, rates)
    if len(interior) != 8:
        raise PackError("Expected eight intermediate rate rows")
    # The two endpoint rows are independently verified against printed Table 1.6.1.
    if not re.search(r"\b15\b.{0,100}\b8\b", endpoints, re.S) or not re.search(
        r"7\s*[-–]\s*28.{0,100}2\s*[-–]\s*15", endpoints, re.S
    ):
        raise PackError("ARR rate endpoint values not found")
    rate_rows = [("3600", "7", "15", "28")]
    for duration, central, lower, upper in interior:
        rate_rows.append((str(int(float(duration) * 3600)), lower, central, upper))
    rate_rows.append(("86400", "2", "8", "15"))
    cells = re.findall(triple, projections)
    if len(cells) != 12 or not all(ssp in projections for ssp in SSPS):
        raise PackError("Expected the complete four-pathway projection table")
    axes = [(ssp, start, end) for start, end in HORIZONS for ssp in SSPS]
    projection_rows = [
        (ssp, str(start), str(end), lower, central, upper)
        for (ssp, start, end), (central, lower, upper) in zip(axes, cells, strict=True)
    ]
    return _csv_bytes("rates", rate_rows), _csv_bytes("projections", projection_rows)


def read_book(source: Path) -> PdfReader:
    """Verify the ARR Book 1 v4.2 edition before reading any layout-dependent pages."""
    require_regular(source)
    original = read_limited(source, 128 * 1024**2)
    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256:
        raise PackError("ARR PDF does not match the verified publisher source SHA-256")
    reader = PdfReader(io.BytesIO(original))
    if len(reader.pages) != 192:
        raise PackError("Unexpected ARR PDF page count")
    return reader


def prepare_arr_pdf(source: Path, output: Path) -> dict[str, str]:
    """Extract the pinned ARR Book 1 v4.2 climate tables.

    Parameters
    ----------
    source : Path
        Original publisher PDF matching the reviewed digest and page layout.
    output : Path
        New output directory for the extracted CSVs and canonical JSON payloads.

    Returns
    -------
    dict[str, str]
        SHA-256 digests keyed by extracted CSV and prepared JSON filenames.

    Notes
    -----
    The fixed layout binds extraction to the reviewed edition. See docs/SCENARIO_PREPARATION.md.
    """
    reader = read_book(source)
    notice, endpoints, projections, rates = (
        reader.pages[i].extract_text(extraction_mode="layout") for i in (1, 180, 181, 189)
    )
    if "Creative Commons Attribution 4.0" not in notice:
        raise PackError("ARR source copyright page not found")
    rate_csv, projection_csv = _transcriptions(endpoints, projections, rates)
    rate_json = json_bytes(prepare_table("rates", rate_csv))
    projection_json = json_bytes(prepare_table("projections", projection_csv))
    if hashlib.sha256(rate_json).hexdigest() != RATES_SHA256:
        raise PackError("Rate payload differs from the independent rendered-page comparison")
    if hashlib.sha256(projection_json).hexdigest() != PROJECTIONS_SHA256:
        raise PackError("Projection payload differs from the independent rendered-page comparison")
    files = {
        "rates.csv": rate_csv,
        "projections.csv": projection_csv,
        "rates.json": rate_json,
        "projections.json": projection_json,
    }
    digests = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    receipt = {
        "source_sha256": SOURCE_SHA256,
        "source_locator": "ARR Book 1 v4.2 printed pp. 165, 166, 174",
        "files_sha256": digests,
        "status": "verified-candidate-not-admitted",
    }
    require_regular(output.parent, directory=True)
    output.mkdir()
    try:
        for name, data in files.items():
            with (output / name).open("xb") as stream:
                stream.write(data)
        with (output / "receipt.json").open("xb") as stream:
            stream.write(json_bytes(receipt))
    except BaseException:
        shutil.rmtree(output)
        raise
    return digests


def main() -> None:
    """Run the arr v42 command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Exact verified publisher PDF")
    parser.add_argument("output", type=Path, help="New owner-controlled output directory")
    args = parser.parse_args()
    digests = prepare_arr_pdf(cast(Path, args.source), cast(Path, args.output))
    print("Prepared exact ARR candidates; no rights or scientific admission")
    for name, digest in sorted(digests.items()):
        print(f"{name}: SHA-256 {digest}")


if __name__ == "__main__":
    main()
