"""Build an opted-in public distribution in read-only CI."""

import json
import os
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from tools.contract import MAX_MANIFEST, file_digest, json_bytes, parse_index, parse_manifest, verify_stream
from tools.preparation.build_pack import build_pack
from tools.preparation.direct_download import write_direct
from tools.verification import distribution as dist
from tools.verification import release as pub
from tools.verification.reference_install import install, verify_installed


def prepare(source: Path, work: Path, output: Path, version: str) -> None:
    """Read only manifest-bound paths. Never run code or extract arbitrary ZIP entries."""
    staged = work / "profile"
    staged.mkdir()
    with ZipFile(source) as archive:
        for name, limit in [("manifest.json", MAX_MANIFEST), ("pmp-gis.qgs", 32 * 1024**2)]:
            pub.require(archive.getinfo(name).file_size <= limit, "Input metadata too large")
        raw = archive.read("manifest.json")
        manifest = parse_manifest(raw)
        pub.require(manifest["distribution"] == "public" and manifest["profile"] == "complete", "Public complete only")
        expected = ["manifest.json", "pmp-gis.qgs", *manifest["files"]]
        pub.require(sorted(archive.namelist()) == sorted(expected), "Unexpected or duplicate source files")
        viewer = archive.read("pmp-gis.qgs")
        (staged / "manifest.json").write_bytes(raw)
        for name, digest in manifest["files"].items():
            path = staged / name
            path.parent.mkdir(parents=True, exist_ok=True)
            pub.require(archive.getinfo(name).file_size == digest["bytes"], "Input size mismatch")
            with archive.open(name) as reader, path.open("xb") as writer:
                verify_stream(reader, digest, writer)
    bundle, index = build_pack(staged, output)
    installed = install(index, bundle, work / "installed")
    pub.require(verify_installed(installed, parse_index(index.read_bytes())) == manifest, "Installation differs")
    readme = f"""Hydrology Datapack {version}
Open pmp-gis.qgs and preserve the folder structure.
See profiles/complete/manifest.json and THIRD_PARTY_NOTICES.md under profiles/complete/.
Review coverage, scientific limits and verification records before use.
For PMP Toolkit use the separate {bundle.name}, index and project.json.
"""
    write_direct(
        output / f"hydrology-datapack-{version}-direct.zip", installed, manifest, viewer, readme=readme.encode()
    )
    project = dict(
        schema_version=1, data_root="installed", indices=[dict(path=index.name, sha256=pub.file_hash(index))]
    )
    (output / "project.json").write_bytes(json_bytes(project))
    (output / "checksums.json").write_bytes(json_bytes({p.name: file_digest(p) for p in output.iterdir()}))


def main() -> None:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    base = event["pull_request"]["base"]["sha"] if "pull_request" in event else event["before"]
    paths = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", base, "HEAD"], text=True
    ).splitlines()
    inputs = [p for p in paths if p.startswith(dist.PREFIX)]
    if not inputs:
        return
    pub.require(
        len(paths) == 1
        and subprocess.check_output(["git", "diff", "--name-only", "--diff-filter=A", base, "HEAD"], text=True).strip()
        == paths[0],
        "Release PR must add only the distribution request",
    )
    data = dist.request(Path(inputs[0]))
    artifact = pub.api(f"actions/artifacts/{data['artifact_id']}")
    run = pub.api(f"actions/runs/{artifact['workflow_run']['id']}")
    pub.require(
        run["head_repository"]["full_name"] == pub.REPO
        and run["head_branch"] == "main"
        and run["event"] in ("workflow_dispatch", "push")
        and run["conclusion"] == "success",
        "Require successful main preparation evidence",
    )
    output = Path("build/distribution")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        source = work / "prepared.zip"
        dist.fetch(artifact, source, data["sha256"])
        prepare(source, work, output, data["publish"][1:])
    items = dist.inventory(output)
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf8") as report:
        print(dist.notes(data, items), file=report)
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf8") as out:
        print("inventory=" + dist.fingerprint(items), file=out)


if __name__ == "__main__":
    main()
