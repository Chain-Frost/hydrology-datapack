import hashlib
import io
import sys
from pathlib import Path
from typing import Any

import pytest
from jsonschema import ValidationError

from tools.contract import MANIFEST_NAME, NOTICE_INDEX, PackError, file_digest, json_bytes, parse_manifest, read_json
from tools.preparation import arr_loss_rates, arr_v42
from tools.preparation.arr_v42 import prepare_arr_pdf
from tools.preparation.scenario_tables import HEADERS, LOSS_REGION_GROUPS, Kind


def test_wrong_edition_refused_before_output(tmp_path: Path) -> None:
    source = tmp_path / "wrong.pdf"
    source.write_bytes(b"not the verified publisher source")
    with pytest.raises(PackError, match="verified publisher source"):
        prepare_arr_pdf(source, tmp_path / "candidate")
    assert not (tmp_path / "candidate").exists()


@pytest.mark.parametrize("separator", ["-", "–", "−"])
def test_transcription_preserves_table_axes_and_bounds(separator: str) -> None:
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


class FakePage:
    def __init__(self, text: str = "") -> None:
        self.text = text

    def extract_text(self, *, extraction_mode: str) -> str:
        assert extraction_mode == "layout"
        return self.text


class FakeReader:
    def __init__(self, stream: io.BytesIO) -> None:
        assert stream.read() == PDF_BYTES
        self.pages = [FakePage() for _ in range(192)]
        self.pages[1] = FakePage("Creative Commons Attribution 4.0\nThird-Party Material\nSynthetic copyright terms.")
        self.pages[4] = FakePage("Status of this document\nSynthetic status limitations.")
        self.pages[180] = FakePage("Table 1.6.1 15 8 7–28 2–15")
        self.pages[181] = FakePage(
            "Table 1.6.2 SSP1-2.6 SSP2-4.5 SSP3-7.0 SSP5-8.5 " + " ".join(f"{i} (0–15)" for i in range(1, 13))
        )
        self.pages[189] = FakePage(
            "6.8. References " + " ".join(f"{hour} hour 10 (9–11)" for hour in (1.5, 2, 3, 4.5, 6, 9, 12, 18))
        )


PDF_BYTES = b"synthetic PDF reader input"
LOSS_EVIDENCE = (
    b"# Synthetic verification evidence\n\n"
    b"## Transformation: arr.climate.loss-rates\n\n"
    b"- Preparation steps: Transcribe synthetic CSV into JSON.\n"
    b"- Value treatment: unchanged\n"
    b"- Values and precision: Retain signed decimal coefficients.\n"
    b"- Structure and metadata: Separate initial from continuing loss.\n"
    b"- Preserved: Keep the source region labels.\n"
)
REFERENCE_PERIOD = {"start_year": 1961, "end_year": 1990}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def source_pdf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    source = tmp_path / "source.pdf"
    source.write_bytes(PDF_BYTES)
    monkeypatch.setattr(arr_v42, "SOURCE_SHA256", sha256(PDF_BYTES))
    monkeypatch.setattr(arr_v42, "PdfReader", FakeReader)
    monkeypatch.setattr(arr_loss_rates, "SOURCE_SHA256", sha256(PDF_BYTES))
    return source


@pytest.fixture
def rate_payloads(monkeypatch: pytest.MonkeyPatch) -> dict[str, bytes]:
    rates = [
        {"duration_s": seconds, "lower": low, "central": central, "upper": upper}
        for seconds, (low, central, upper) in (
            (3600, (7.0, 15.0, 28.0)),
            *((seconds, (9.0, 10.0, 11.0)) for seconds in (5400, 7200, 10800, 16200, 21600, 32400, 43200, 64800)),
            (86400, (2.0, 8.0, 15.0)),
        )
    ]
    projections = [
        {
            "ssp": ssp,
            "horizon": {"start_year": start, "end_year": start + 19},
            "lower_c": 0.0,
            "central_c": float(offset + index),
            "upper_c": 15.0,
        }
        for index, ssp in enumerate(("SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"), 1)
        for start, offset in ((2021, 0), (2041, 4), (2081, 8))
    ]
    payloads = {
        "rates.json": json_bytes({"rows": rates}),
        "projections.json": json_bytes({"reference_period": REFERENCE_PERIOD, "rows": projections}),
    }
    monkeypatch.setattr(arr_v42, "RATES_SHA256", sha256(payloads["rates.json"]))
    monkeypatch.setattr(arr_v42, "PROJECTIONS_SHA256", sha256(payloads["projections.json"]))
    return payloads


def test_pdf_stages_csv_payloads_and_receipt(
    source_pdf: Path,
    rate_payloads: dict[str, bytes],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    dest = source_pdf.parent / "candidate"
    monkeypatch.setattr(sys, "argv", ["arr_v42", str(source_pdf), str(dest)])
    arr_v42.main()
    digests = {path.name: sha256(path.read_bytes()) for path in dest.iterdir() if path.name != "receipt.json"}
    assert digests.keys() == {"rates.csv", "projections.csv", *rate_payloads}
    assert read_json((dest / "receipt.json").read_bytes()) == {
        "source_sha256": sha256(PDF_BYTES),
        "source_locator": "ARR Book 1 v4.2 printed pp. 165, 166, 174",
        "files_sha256": digests,
        "status": "verified-candidate-not-admitted",
    }
    for filename, expected in rate_payloads.items():
        assert (dest / filename).read_bytes() == expected
    assert digests["rates.json"] in capsys.readouterr().out
    with pytest.raises(FileExistsError):
        prepare_arr_pdf(source_pdf, dest)
    assert (dest / "rates.json").read_bytes() == rate_payloads["rates.json"]


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("page-count", "page count"),
        ("copyright", "source copyright page"),
        ("RATES_SHA256", "Rate payload"),
        ("PROJECTIONS_SHA256", "Projection payload"),
        ("write", "simulated write failure"),
    ],
)
def test_pdf_failure_does_not_publish_partial_output(
    source_pdf: Path,
    rate_payloads: dict[str, bytes],
    monkeypatch: pytest.MonkeyPatch,
    failure: str,
    message: str,
) -> None:
    dest = source_pdf.parent / "candidate"

    def changed_reader(stream: io.BytesIO) -> FakeReader:
        reader = FakeReader(stream)
        if failure == "page-count":
            reader.pages.pop()
        else:
            reader.pages[1] = FakePage("Missing licence")
        return reader

    original_open = Path.open

    def blocked_open(path: Path, mode: str = "r") -> Any:
        if path == dest / "receipt.json" and mode == "xb":
            assert (dest / "rates.json").read_bytes() == rate_payloads["rates.json"]
            raise OSError("simulated write failure")
        return original_open(path, mode)

    if failure in {"page-count", "copyright"}:
        monkeypatch.setattr(arr_v42, "PdfReader", changed_reader)
    elif failure == "write":
        monkeypatch.setattr(Path, "open", blocked_open)
    else:
        monkeypatch.setattr(arr_v42, failure, "0" * 64)
    with pytest.raises(OSError if failure == "write" else PackError, match=message):
        prepare_arr_pdf(source_pdf, dest)
    assert not dest.exists()


@pytest.fixture
def loss_candidate(source_pdf: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path, bytes]:
    csv_path = source_pdf.with_suffix(".csv")
    csv_path.write_bytes(
        (",".join(HEADERS["loss-rates"]) + "\n").encode()
        + "".join(f"{group},-2.125,-3.5,0,1.5,-1,3,1961-1990,1.6.3\n" for group in LOSS_REGION_GROUPS).encode()
    )
    expected = json_bytes(
        {
            "reference_period": REFERENCE_PERIOD,
            "rows": [
                {
                    "regions": group.split("; "),
                    "il": {"lower": -3.5, "central": -2.125, "upper": 0.0},
                    "cl": {"lower": -1.0, "central": 1.5, "upper": 3.0},
                }
                for group in LOSS_REGION_GROUPS
            ],
        }
    )
    evidence = source_pdf.parent / "evidence.md"
    evidence.write_bytes(LOSS_EVIDENCE)
    monkeypatch.setattr(arr_loss_rates, "EVIDENCE", evidence)
    monkeypatch.setattr(arr_loss_rates, "CSV_SHA256", sha256(csv_path.read_bytes()))
    monkeypatch.setattr(arr_loss_rates, "PAYLOAD_SHA256", sha256(expected))
    monkeypatch.setattr(arr_loss_rates, "PAYLOAD_BYTES", len(expected))
    return csv_path, source_pdf.parent / "loss-candidate", expected


def test_loss_candidate_binds_notice_resource_and_evidence(
    source_pdf: Path,
    loss_candidate: tuple[Path, Path, bytes],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    csv_path, dest, expected = loss_candidate
    monkeypatch.setattr(sys, "argv", ["arr_loss_rates", str(source_pdf), str(csv_path), str(dest), "1.2.3"])
    arr_loss_rates.main()
    assert sha256(expected) in capsys.readouterr().out
    manifest = parse_manifest((dest / MANIFEST_NAME).read_bytes())
    assert manifest["distribution"] == "authorised-local"
    assert manifest["toolkit_versions"] == ["1.2.3"]
    source = manifest["sources"][arr_loss_rates.SOURCE_ID]
    assert source["sha256"] == sha256(PDF_BYTES)
    assert source["notice"] == arr_loss_rates.NOTICE_PATH
    (resource,) = manifest["resources"]
    assert resource["source_ids"] == [arr_loss_rates.SOURCE_ID]
    assert resource["rights"]["status"] == "authorised-local"
    assert (dest / resource["path"]).read_bytes() == expected
    assert (dest / resource["verification"]["evidence"]).read_bytes() == LOSS_EVIDENCE
    notice = (dest / source["notice"]).read_text(encoding="utf-8")
    assert arr_loss_rates.SOURCE_URL in notice
    assert "Third-Party Material\nSynthetic copyright terms." in notice
    assert "Status of this document\nSynthetic status limitations." in notice
    assert source["notice"] in (dest / NOTICE_INDEX).read_text(encoding="utf-8")
    assert manifest["files"] == {name: file_digest(dest / name) for name in manifest["files"]}
    with pytest.raises(PackError, match="destination already exists"):
        arr_loss_rates.stage_candidate(source_pdf, csv_path, dest, "1.2.3")
    assert (dest / resource["path"]).read_bytes() == expected


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("source", "SHA-256 mismatch for original source"),
        ("csv", "SHA-256 mismatch for reviewed transcription"),
        ("digest", "independent CSV reconstruction"),
        ("size", "independent CSV reconstruction"),
        ("licence", "copyright"),
        ("third-party", "third-party terms"),
        ("status", "status notice"),
        ("source-changed", "verified publisher source SHA-256"),
    ],
)
def test_loss_candidate_failures_leave_no_staged_output(
    source_pdf: Path,
    loss_candidate: tuple[Path, Path, bytes],
    monkeypatch: pytest.MonkeyPatch,
    failure: str,
    message: str,
) -> None:
    csv_path, dest, expected = loss_candidate

    def changed_reader(stream: io.BytesIO) -> FakeReader:
        reader = FakeReader(stream)
        if failure == "licence":
            reader.pages[1] = FakePage("Third-Party Material")
        elif failure == "third-party":
            reader.pages[1] = FakePage("Creative Commons Attribution 4.0")
        else:
            reader.pages[4] = FakePage("No status")
        return reader

    prepare_file = arr_loss_rates.prepare_file

    def changed_source(kind: Kind, source: Path, source_pin: str, csv: Path, csv_pin: str, output: Path) -> str:
        digest = prepare_file(kind, source, source_pin, csv, csv_pin, output)
        source.write_bytes(b"source replaced during staging")
        return digest

    if failure == "source":
        source_pdf.write_bytes(b"changed PDF")
    elif failure == "csv":
        csv_path.write_bytes(b"changed CSV")
    elif failure == "digest":
        monkeypatch.setattr(arr_loss_rates, "PAYLOAD_SHA256", "0" * 64)
    elif failure == "size":
        monkeypatch.setattr(arr_loss_rates, "PAYLOAD_BYTES", len(expected) + 1)
    elif failure == "source-changed":
        monkeypatch.setattr(arr_loss_rates, "prepare_file", changed_source)
    else:
        monkeypatch.setattr(arr_v42, "PdfReader", changed_reader)
    with pytest.raises(PackError, match=message):
        arr_loss_rates.stage_candidate(source_pdf, csv_path, dest, "1.2.3")
    assert not dest.exists()
    assert not list(dest.parent.glob(".loss-rates-*"))


def test_loss_payload_rejects_missing_required_rows() -> None:
    with pytest.raises(ValidationError, match="'rows' is a required property"):
        arr_loss_rates.validate_payload(json_bytes({"reference_period": REFERENCE_PERIOD}))
