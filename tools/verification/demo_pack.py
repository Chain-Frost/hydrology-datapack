"""Create a fictional prepared resource and exercise packaging without source dependencies at install time."""

import argparse
import csv
import shutil
from pathlib import Path

from tools.contract import BOOTSTRAP_TOOLKIT_VERSION, NOTICE_INDEX, file_digest, json_bytes
from tools.preparation.build_pack import build_pack

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures"
TOOLKIT_VERSION = BOOTSTRAP_TOOLKIT_VERSION
DATASET = "synthetic.signal"


def stage_synthetic(staged: Path, pack_version: str) -> None:
    """Stage the invented demonstration resource and accompanying evidence."""
    source_path = FIXTURES / "synthetic-source.csv"
    with source_path.open(encoding="utf-8", newline="") as stream:
        samples = [(int(row["sample"]), int(row["signal"])) for row in csv.DictReader(stream)]
    resource_path = "resources/signal.json"
    notice_path = "notices/synthetic.md"
    evidence_path = "verification/signal.md"
    files = {
        resource_path: json_bytes({"samples": [x for x, _ in samples], "signal": [y for _, y in samples]}),
        notice_path: (FIXTURES / "synthetic-source-notice.md").read_bytes(),
        NOTICE_INDEX: b"# Data notices\n\n[Synthetic signal samples](notices/synthetic.md)\n",
        evidence_path: b"# Synthetic validation\n\nThe fixture test compares every value and its axis against the "
        b"four declared fictional sample pairs. The tests also check version pins and byte hashes.\n",
    }
    for name, content in files.items():
        path = staged / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    manifest = {
        "schema_version": 2,
        "pack_version": pack_version,
        "profile": "core",
        "distribution": "synthetic",
        "toolkit_versions": [TOOLKIT_VERSION],
        "files": {name: file_digest(staged / name) for name in files},
        "sources": {
            "synthetic.samples": {
                "publisher": "Hydrology Datapack contributors",
                "rightsholder": "Hydrology Datapack contributors",
                "title": "Synthetic signal samples",
                "edition": "fixture 1",
                "official_url": "https://github.com/Chain-Frost/hydrology-datapack",
                "acquisition_id": "synthetic fixture in Git",
                "original_name": source_path.name,
                "sha256": file_digest(source_path)["sha256"],
                "notice": notice_path,
            }
        },
        "resources": [
            {
                "id": DATASET,
                "version": "1.0.0",
                "schema": "synthetic.signal-v1",
                "path": resource_path,
                "format": "json",
                "source_ids": ["synthetic.samples"],
                "locator": "CSV rows 2–5, sample and signal columns",
                "conversion": {
                    "method": "synthetic",
                    "tool": "tools.verification.demo_pack",
                    "version": "1",
                    "operator": "Hydrology Datapack fixture author",
                },
                "units": "dimensionless",
                "precision": "exact integers",
                "uncertainty": "none for the invented values",
                "coverage": "four invented sample positions",
                "interpolation": "none",
                "rights": {
                    "status": "synthetic",
                    "basis": "Original test values with an explicit permission notice",
                    "reviewer": "Hydrology Datapack fixture author",
                    "date": "2026-11-28",
                },
                "verification": {
                    "status": "synthetic-test",
                    "reviewer": "Automated contract tests",
                    "evidence": evidence_path,
                    "date": "2026-11-28",
                    "tolerance": "exact fixture values and hashes",
                    "known_limitations": "Fictional data for infrastructure tests only",
                },
            }
        ],
    }
    (staged / "manifest.json").write_bytes(json_bytes(manifest))


def main() -> None:
    """Run the demo pack command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="new scratch directory")
    args = parser.parse_args()
    work: Path = args.work
    work.mkdir(parents=True)
    staged = work / "staged"
    stage_synthetic(staged, "0.1.0-synthetic.1")
    try:
        for path in build_pack(staged, work / "release"):
            print(f"{path.name} {path.stat().st_size} bytes {file_digest(path)['sha256']}")
    finally:
        shutil.rmtree(staged)


if __name__ == "__main__":
    main()
