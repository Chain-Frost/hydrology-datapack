"""Build a single-extraction QGIS and offline Toolkit distribution."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from tools.contract import (
    INSTALL_RECEIPT,
    MANIFEST_NAME,
    MAX_ASSET,
    MAX_MANIFEST,
    Manifest,
    file_digest,
    json_bytes,
    parse_index,
    parse_manifest,
    verify_stream,
)
from tools.preparation.build_pack import build_pack
from tools.preparation.direct_download import PREFIX, WA, validate_viewer, zip_member
from tools.preparation.gsam_preburst_profile import PROFILE
from tools.preparation.source_notices import verify_notice_index
from tools.verification import distribution as dist
from tools.verification import release as pub
from tools.verification.reference_install import install, verify_installed

COMPLETE = "complete"
REGISTRY = "registry"
VIEWER = "pmp-gis.qgs"
PREBURST_IDS = {
    f"gsam.preburst.{zone}.{hours}h"
    for zone, durations in (("coastal", (24, 36, 48, 72, 96)), ("inland", (24, 36, 48, 72)))
    for hours in durations
}


def profile_members(archive: ZipFile, prefix: str, profile: str) -> tuple[bytes, Manifest, set[str]]:
    """Read a profile manifest and check its archive member inventory."""
    name = prefix + MANIFEST_NAME
    pub.require(archive.getinfo(name).file_size <= MAX_MANIFEST, "Manifest exceeds its byte limit")
    raw = archive.read(name)
    manifest = parse_manifest(raw)
    pub.require(
        manifest["distribution"] == "public" and manifest["profile"] == profile,
        f"Expected public {profile} profile",
    )
    return raw, manifest, {name, *(prefix + path for path in manifest["files"])}


def unpack_profile(archive: ZipFile, prefix: str, raw: bytes, manifest: Manifest, directory: Path) -> None:
    """Extract the profile while verifying the manifest's pinned file contents."""
    directory.mkdir(parents=True)
    (directory / MANIFEST_NAME).write_bytes(raw)
    for name, digest in manifest["files"].items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        pub.require(archive.getinfo(prefix + name).file_size == digest["bytes"], "Input size mismatch")
        with archive.open(prefix + name) as reader, path.open("xb") as writer:
            verify_stream(reader, digest, writer)


def write_distribution(baseline: Path, preburst: Path, viewer: bytes, output: Path, version: str) -> None:
    """Write the combined baseline and GSAM pre-burst distribution."""
    pub.require(bool(re.fullmatch(dist.VERSION, "v" + version)), "Invalid distribution version")
    profiles: list[tuple[Path, bytes, Manifest]] = []
    for directory in (baseline, preburst):
        receipt = (directory / INSTALL_RECEIPT).read_bytes()
        manifest = verify_installed(directory, parse_index(receipt))
        verify_notice_index(directory, manifest)
        profiles.append((directory, receipt, manifest))
    complete = profiles[0][2]
    antecedent = profiles[1][2]
    baseline_ids = {item["id"] for item in complete["resources"]}
    pub.require(
        complete["profile"] == COMPLETE
        and len(baseline_ids) == 27
        and WA in complete["files"]
        and not baseline_ids & PREBURST_IDS,
        "Expected the 27-resource baseline including WA design rainfall",
    )
    pub.require(
        antecedent["profile"] == PROFILE
        and {item["id"] for item in antecedent["resources"]} == PREBURST_IDS
        and all(item["schema"] == "gsam.preburst-v1" for item in antecedent["resources"]),
        "Expected all nine GSAM pre-burst series",
    )
    preburst_index = parse_index(profiles[1][1])["asset"]["name"].removesuffix(".zip") + ".index.json"
    preburst_hash = file_digest(preburst / INSTALL_RECEIPT)["sha256"]
    readme = f"""Hydrology Datapack {version}
Extract this archive into an empty directory. Open pmp-gis.qgs in QGIS.
With a compatible PMP Toolkit, run from this directory:
  pmp-toolkit data verify --config project.json
The extracted baseline is ready to use offline with project.json.
Verify the historical GSAM pre-burst profile with:
  pmp-toolkit data verify --config preburst.json
For a compatible Toolkit export command, supply these pre-burst arguments:
  --preburst {REGISTRY} {preburst_index} {preburst_hash}
See the manifests, source notices and verification records under registry/.
Review coverage, scientific limits and verification records before use.
""".encode()
    output.mkdir(parents=True)
    target = output / dist.asset_name(version)
    indices: list[dict[str, str]] = []
    with ZipFile(target, "x", allowZip64=False) as archive:
        archive.writestr(zip_member("README.txt"), readme)
        prefix = f"{REGISTRY}/{complete['pack_version']}/{COMPLETE}/"
        checked_viewer = validate_viewer(viewer, complete).replace(b"./" + PREFIX.encode(), b"./" + prefix.encode())
        archive.writestr(zip_member(VIEWER), validate_viewer(checked_viewer, complete, prefix=prefix))
        for directory, receipt, manifest in profiles:
            profile = manifest["profile"]
            prefix = f"{REGISTRY}/{manifest['pack_version']}/{profile}/"
            index_name = parse_index(receipt)["asset"]["name"].removesuffix(".zip") + ".index.json"
            archive.writestr(zip_member(index_name), receipt)
            indices.append({"path": index_name, "sha256": file_digest(directory / INSTALL_RECEIPT)["sha256"]})
            files = {
                MANIFEST_NAME: file_digest(directory / MANIFEST_NAME),
                INSTALL_RECEIPT: file_digest(directory / INSTALL_RECEIPT),
                **manifest["files"],
            }
            for name, digest in sorted(files.items()):
                with (directory / name).open("rb") as reader, archive.open(zip_member(prefix + name), "w") as writer:
                    verify_stream(reader, digest, writer)
        for name, selected in zip(("project.json", "preburst.json"), indices, strict=True):
            config = dict(schema_version=1, data_root=REGISTRY, indices=[selected])
            archive.writestr(zip_member(name), json_bytes(config))
    pub.require(target.stat().st_size <= MAX_ASSET, "Distribution exceeds the release size limit")
    (output / "checksums.json").write_bytes(json_bytes(dist.inventory(output)))


def prepare(source: Path, work: Path, output: Path, version: str) -> None:
    """Build the combined distribution from a reviewed staged source."""
    staged = work / "profiles"
    with ZipFile(source) as archive:
        pub.require(archive.getinfo(VIEWER).file_size <= 32 * 1024**2, "Viewer exceeds its byte limit")
        manifests = [(name, *profile_members(archive, name + "/", name)) for name in (COMPLETE, PROFILE)]
        expected = {VIEWER, *(path for _, _, _, members in manifests for path in members)}
        pub.require(sorted(archive.namelist()) == sorted(expected), "Unexpected or duplicate source files")
        viewer = archive.read(VIEWER)
        for name, raw, manifest, _ in manifests:
            unpack_profile(archive, name + "/", raw, manifest, staged / name)
    installed: list[Path] = []
    for name in (COMPLETE, PROFILE):
        bundle, index = build_pack(staged / name, work / "sealed" / name)
        installed.append(install(index, bundle, work / "installed"))
    baseline, preburst = installed
    write_distribution(baseline, preburst, viewer, output, version)


def _pinned_asset(donors: Path, tag: str, suffix: str) -> Path:
    (item,) = [a for a in pub.load_record(tag)["assets"] if a["name"].endswith(suffix)]
    path = donors / item["name"]
    pub.require(file_digest(path) == {"sha256": item["sha256"], "bytes": item["bytes"]}, f"Changed donor: {path.name}")
    return path


def replay(donors: Path, work: Path, output: Path, version: str, *, stage_source: Path | None = None) -> None:
    """Reproduce the distribution from pinned local donor release assets."""
    direct = _pinned_asset(donors, "v1.3.0", "-direct.zip")
    baseline_index = _pinned_asset(donors, "v1.3.0", "-complete.index.json")
    supplement = _pinned_asset(donors, "v1.3.1", "-preburst.zip")
    supplement_index = _pinned_asset(donors, "v1.3.1", "-preburst.index.json")
    baseline = work / COMPLETE
    with ZipFile(direct) as archive:
        raw, manifest, members = profile_members(archive, PREFIX, COMPLETE)
        pub.require(sorted(archive.namelist()) == sorted(members | {VIEWER, "README.txt"}), "Unexpected donor files")
        unpack_profile(archive, PREFIX, raw, manifest, baseline)
        (baseline / INSTALL_RECEIPT).write_bytes(baseline_index.read_bytes())
        viewer = archive.read(VIEWER)
    preburst = install(supplement_index, supplement, work / "installed")
    write_distribution(baseline, preburst, viewer, output, version)
    if stage_source is not None:
        stage_source.mkdir(parents=True)
        (stage_source / VIEWER).write_bytes(viewer)
        for directory in (baseline, preburst):
            shutil.copytree(directory, stage_source / directory.name, ignore=shutil.ignore_patterns(INSTALL_RECEIPT))


def main() -> None:
    """Run the distribution command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", nargs=3, metavar=("DONORS", "OUTPUT", "VERSION"))
    parser.add_argument("--stage-source", type=Path, help="Also write the prepared source artifact directory")
    args = parser.parse_args()
    if args.replay:
        donors, output, version = args.replay
        with tempfile.TemporaryDirectory() as tmp:
            replay(Path(donors), Path(tmp), Path(output), version, stage_source=args.stage_source)
        return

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
