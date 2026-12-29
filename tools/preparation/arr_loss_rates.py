"""Stage a source-bound ARR loss-rate candidate; never admit or publish it."""

import argparse
import hashlib
import io
import tempfile
from pathlib import Path
from typing import cast

from jsonschema import Draft202012Validator, validate
from pypdf import PdfReader

from tools.contract import (
    MANIFEST_NAME,
    NOTICE_INDEX,
    SCHEMAS,
    PackError,
    file_digest,
    json_bytes,
    parse_manifest,
    read_json,
    read_limited,
    require_regular,
)
from tools.preparation.arr_v42 import SOURCE_SHA256
from tools.preparation.scenario_tables import prepare_file
from tools.preparation.source_notices import render_notice_index

CSV_SHA256 = "cc4dcc270f9cba287d6e4a5af52058fa048238a73c8ca8cb153cebabfada2825"
PAYLOAD_SHA256 = "2dd24b2bd3ddc27e079c5baee421aa0e59fd13876f6749a67dccb675e5dd682d"
PAYLOAD_BYTES = 1960
LOCAL_PACK_VERSION = "0.1.0-local.loss.3"
RESOURCE_ID = "arr.climate.loss-rates"
SCHEMA_ID = "arr.climate.loss-rates-v1"
PROFILE = "climate-loss-rates"
SOURCE_ID = "arr.book1.v42"
SOURCE_URL = "https://www.arr-software.org/pdfs/ARR_190514_Book1_V4.2.pdf"
RESOURCE_PATH = "resources/loss-rates.json"
NOTICE_PATH = "notices/arr-book1-v42.md"
EVIDENCE_PATH = "verification/arr-loss-rates.md"
EVIDENCE = Path(__file__).resolve().parents[2] / "docs" / "ARR_LOSS_RATE_VERIFICATION.md"


def validate_payload(data: bytes) -> None:
    """Check a prepared ARR regional loss-rate payload against its JSON Schema.

    The producer separately checks source precision and ordered numeric bounds.
    """
    schema = cast(dict[str, object], read_json((SCHEMAS / "payloads" / f"{SCHEMA_ID}.json").read_bytes()))
    validate(read_json(data), schema, cls=Draft202012Validator)


def _source_notice(source: Path) -> bytes:
    original = read_limited(source, 128 * 1024**2)
    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256:
        raise PackError("ARR original source changed")
    reader = PdfReader(io.BytesIO(original))
    if len(reader.pages) != 192:
        raise PackError("Unexpected ARR PDF page count")
    copyright_page = reader.pages[1].extract_text(extraction_mode="layout")
    status_page = reader.pages[4].extract_text(extraction_mode="layout")
    if "Creative Commons Attribution 4.0" not in copyright_page or "Third-Party Material" not in copyright_page:
        raise PackError("ARR original copyright and third-party terms not found")
    if "Status of this document" not in status_page:
        raise PackError("ARR original status notice not found")
    return (
        "# ARR Book 1 v4.2 source notice\n\n"
        f"Original unmodified PDF: <{SOURCE_URL}>\n\n"
        "Licence: <https://creativecommons.org/licenses/by/4.0/>.\n\n"
        "Publisher text extracted from PDF pages 2 and 5 (one-based). "
        "The PDF remains authoritative for its presentation.\n\n"
        "## Publisher copyright and third-party terms\n\n"
        f"{copyright_page.strip()}\n\n"
        "## Publisher status and limitations\n\n"
        f"{status_page.strip()}\n\n"
        "## Prepared representation\n\n"
        "Table 1.6.3 identifies the CSIRO and Bureau of Meteorology (2015) region clusters "
        "and is adapted from Ho et al. (2023), Changes in flood-associated rainfall losses "
        "under climate change, <https://doi.org/10.1016/j.jhydrol.2023.129950>. "
        "Only ARR guideline group labels and coefficients are represented in JSON; "
        "no research article, map, provider geometry or Data Hub factor table is redistributed. "
        "This candidate is authorised-local pending independent admission.\n"
    ).encode()


def stage_candidate(source: Path, csv: Path, output: Path, toolkit_version: str) -> None:
    """Stage a source-bound ARR loss-rate candidate from the reviewed PDF and CSV."""
    require_regular(output.parent, directory=True)
    if output.exists() or output.is_symlink():
        raise PackError("Candidate destination already exists")
    with tempfile.TemporaryDirectory(prefix=".loss-rates-", dir=output.parent) as scratch:
        staged = Path(scratch) / "profile"
        for folder in ("resources", "notices", "verification"):
            (staged / folder).mkdir(parents=True)
        payload = staged / RESOURCE_PATH
        digest = prepare_file("loss-rates", source, SOURCE_SHA256, csv, CSV_SHA256, payload)
        if digest != PAYLOAD_SHA256 or payload.stat().st_size != PAYLOAD_BYTES:
            raise PackError("Loss-rate payload differs from the independent CSV reconstruction")
        validate_payload(payload.read_bytes())
        (staged / NOTICE_PATH).write_bytes(_source_notice(source))
        (staged / EVIDENCE_PATH).write_bytes(EVIDENCE.read_bytes())
        (staged / NOTICE_INDEX).write_bytes(b"# Provisional source directory\n")
        raw = {
            "schema_version": 2,
            "pack_version": LOCAL_PACK_VERSION,
            "profile": PROFILE,
            "distribution": "authorised-local",
            "toolkit_versions": [toolkit_version],
            "files": {
                path: file_digest(staged / path) for path in (RESOURCE_PATH, NOTICE_PATH, EVIDENCE_PATH, NOTICE_INDEX)
            },
            "sources": {
                SOURCE_ID: {
                    "publisher": "Geoscience Australia",
                    "rightsholder": "Commonwealth of Australia (Geoscience Australia)",
                    "title": "Australian Rainfall and Runoff: A Guide to Flood Estimation, Book 1",
                    "edition": "Version 4.2 (2024 climate chapter update)",
                    "official_url": SOURCE_URL,
                    "acquisition_id": "Ryan Tools #370, 29e526f6e133885ebead8ced5420b65ff167ac6a",
                    "original_name": "ARR_190514_Book1_V4.2.pdf",
                    "sha256": SOURCE_SHA256,
                    "notice": NOTICE_PATH,
                }
            },
            "resources": [
                {
                    "id": RESOURCE_ID,
                    "version": "1.0.0",
                    "schema": SCHEMA_ID,
                    "path": RESOURCE_PATH,
                    "format": "json",
                    "source_ids": [SOURCE_ID],
                    "locator": "Book 1 v4.2, Chapter 6, Table 1.6.3, printed pp. 168-169 (PDF pp. 184-185)",
                    "conversion": {
                        "method": "transcription",
                        "tool": "tools.preparation.scenario_tables loss-rates",
                        "version": "1",
                        "operator": "PMP6-D candidate preparation",
                    },
                    "units": "%/degC",
                    "precision": "Exact published decimal coefficients; binary64 JSON round-trip",
                    "uncertainty": "ARR likely (~66%) lower and upper bounds, separately for IL and CL",
                    "coverage": "Seven national ARR guideline groups, 12 named regions; no geometry",
                    "interpolation": "None; explicit selection only; reference period 1961-1990",
                    "rights": {
                        "status": "authorised-local",
                        "basis": "ARR CC BY 4.0 source assessment; independent public admission pending",
                        "reviewer": "PMP6-D source assessment",
                        "date": "2026-12-06",
                    },
                    "verification": {
                        "status": "independently-verified",
                        "reviewer": "Independent source-cell comparison recorded in Datapack PR #18",
                        "date": "2026-12-05",
                        "evidence": EVIDENCE_PATH,
                        "tolerance": "All 42 source coefficients and 12 names exact; byte-identical JSON",
                        "known_limitations": (
                            "Prior source-cell review only; exact staged profile review and public admission pending. "
                            "No provider mapping or site loss adoption. Example 2 rounding discrepancy retained."
                        ),
                    },
                }
            ],
        }
        manifest = parse_manifest(json_bytes(raw))
        (staged / NOTICE_INDEX).write_bytes(render_notice_index(staged, manifest))
        manifest["files"][NOTICE_INDEX] = file_digest(staged / NOTICE_INDEX)
        encoded = json_bytes(manifest)
        parse_manifest(encoded)
        (staged / MANIFEST_NAME).write_bytes(encoded)
        staged.rename(output)


def main() -> None:
    """Run the arr loss rates command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("toolkit_version", help="Target installed Toolkit version for the candidate check")
    args = parser.parse_args()
    stage_candidate(
        cast(Path, args.source), cast(Path, args.csv), cast(Path, args.output), cast(str, args.toolkit_version)
    )
    print(f"Authorised-local candidate only: {RESOURCE_ID} SHA-256 {PAYLOAD_SHA256}")


if __name__ == "__main__":
    main()
