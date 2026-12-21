"""One owner merge releases the reviewed output of read-only Datapack CI."""

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

from tools.verification import release as pub

PREFIX = ".github/distributions/"
VERSION = r"v(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


def unique(pairs: list[tuple[str, object]]) -> pub.Record:
    pub.require(len(pairs) == len(dict(pairs)), "Duplicate request fields")
    return dict(pairs)


def request(path: Path) -> pub.Record:
    tag = path.stem
    pub.require(
        path.as_posix() == PREFIX + tag + ".json"
        and bool(re.fullmatch(VERSION, tag))
        and not path.is_symlink()
        and not path.parent.is_symlink(),
        "Expected a regular versioned distribution request",
    )
    data: pub.Record = json.loads(path.read_bytes(), object_pairs_hook=unique)
    validate(data, tag)
    return data


def validate(data: pub.Record, tag: str) -> None:
    pub.require(
        bool(re.fullmatch(VERSION, tag))
        and set(data) == {"publish", "artifact_id", "sha256", "evidence", "summary"}
        and data["publish"] == tag
        and type(data["artifact_id"]) is int
        and data["artifact_id"] > 0
        and bool(re.fullmatch("[0-9a-f]{64}", data["sha256"]))
        and bool(
            re.fullmatch(f"https://github.com/{pub.REPO}/issues/[1-9][0-9]*(#issuecomment-[0-9]+)?", data["evidence"])
        )
        and bool(re.fullmatch(r"[- A-Za-z0-9.,()/+]{5,300}", data["summary"])),
        "Invalid publication inputs",
    )


def fetch(artifact: pub.Record, target: Path, digest: str) -> None:
    pub.require(not artifact["expired"] and artifact["digest"] == "sha256:" + digest, "Artifact pin changed")
    with target.open("xb") as out:
        subprocess.run(
            ["gh", "api", f"repos/{pub.REPO}/actions/artifacts/{artifact['id']}/zip"], stdout=out, check=True
        )
    pub.require(pub.file_hash(target) == digest, "Artifact download differs")


def inventory(assets: Path) -> dict[str, pub.Record]:
    return {p.name: {"sha256": pub.file_hash(p), "bytes": p.stat().st_size} for p in sorted(assets.iterdir())}


def fingerprint(items: dict[str, pub.Record]) -> str:
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


def notes(data: pub.Record, items: dict[str, pub.Record]) -> str:
    tag = data["publish"]
    url = f"https://github.com/{pub.REPO}/releases/download/{tag}"
    direct = f"hydrology-datapack-{tag[1:]}-direct.zip"
    (bundle,) = [n for n in items if n.endswith("-complete.zip")]
    index = bundle[:-4] + ".index.json"
    pub.require(set(items) == {direct, bundle, index, "project.json", "checksums.json"}, "Unexpected files")
    rows = "\n".join(f"| [{n}]({url}/{n}) | {a['bytes']:,} | `{a['sha256']}` |" for n, a in items.items())
    return f"""[**Download the data and QGIS project**]({url}/{direct}) ({items[direct]["bytes"]:,} bytes)

{data["summary"]} [Review and scope]({data["evidence"]}).

Extract once and open `pmp-gis.qgs`. Preserve the folder structure.
See `profiles/complete/` for the manifest, source notices, limits and verification records.

### PMP Toolkit

Download the [sealed ZIP]({url}/{bundle}), [index]({url}/{index}) and [configuration]({url}/project.json) together.
Use a compatible Toolkit listed in the manifest.

```sh
pmp-toolkit data install {bundle} --config project.json
pmp-toolkit data verify --config project.json
```

| File | Bytes | SHA-256 |
|---|---:|---|
{rows}
"""


def candidate(data: pub.Record, run: pub.Record, pr: pub.Record) -> pub.Record:
    """Bind main CI output to the exact inventory shown for the reviewed PR head."""
    name = f"distribution-{run['run_attempt']}-"
    assets = pub.api(f"actions/runs/{run['id']}/artifacts")["artifacts"]
    (artifact,) = [a for a in assets if a["name"].startswith(name)]
    key = artifact["name"].removeprefix(name)
    pub.require(not artifact["expired"] and bool(re.fullmatch("[0-9a-f]{64}", key)), "Invalid output inventory")
    head = pr["head"]["sha"]
    previews = pub.api(f"actions/workflows/contract.yml/runs?event=pull_request&head_sha={head}")["workflow_runs"]
    (preview,) = [
        p
        for p in previews
        if p["head_sha"] == head and p["conclusion"] == "success" and p["head_repository"]["full_name"] == pub.REPO
    ]
    reports = pub.api(f"actions/runs/{preview['id']}/artifacts")["artifacts"]
    pub.require(
        any(
            a["name"] == f"preview-{pr['number']}-{preview['run_attempt']}-{key}" and not a["expired"] for a in reports
        ),
        "Distribution differs from reviewed PR output",
    )
    return dict(
        tag=data["publish"],
        source=run["head_sha"],
        ci_run=run["id"],
        preview_run=preview["id"],
        artifact=artifact,
        request=data,
        inventory_sha256=key,
    )


def stage(record: pub.Record, folder: Path) -> None:
    tag = record["tag"]
    source = record["source"]
    artifact = record.pop("artifact")
    package = folder / "ci.zip"
    fetch(artifact, package, artifact["digest"].removeprefix("sha256:"))
    assets = folder / "assets"
    assets.mkdir()
    with ZipFile(package) as archive:
        pub.require(len(archive.infolist()) == 5, "Expected five files")
        for member in archive.infolist():
            pub.require(bool(re.fullmatch("[a-z0-9][a-z0-9.-]+", member.filename)), "Invalid asset path")
            with archive.open(member) as src, (assets / member.filename).open("xb") as out:
                shutil.copyfileobj(src, out)
    items = inventory(assets)
    pub.require(fingerprint(items) == record["inventory_sha256"], "Changed CI assets")
    body = notes(record["request"], items)
    title = f"Hydrology Datapack {tag}"
    pub.guards()
    pub.current(source)
    matches = matching_releases(tag)
    if not matches:
        create_draft(tag, source, title, body, assets)
        matches = matching_releases(tag)
    (release,) = matches
    ids = {a["name"]: a["id"] for a in release["assets"]}
    record.update(
        title=title,
        release_id=release["id"],
        notes_sha256=hashlib.sha256(body.encode()).hexdigest(),
        assets=[dict(name=n, id=ids[n], **item) for n, item in items.items()],
    )
    pub.state(record)


def matching_releases(tag: str) -> list[pub.Record]:
    releases = json.loads(
        subprocess.check_output(["gh", "api", "--paginate", "--slurp", f"repos/{pub.REPO}/releases?per_page=100"])
    )
    return [r for page in releases for r in page if r["tag_name"] == tag]


def create_draft(tag: str, source: str, title: str, body: str, assets: Path) -> None:
    pub.require(pub.api("rulesets/28281885")["enforcement"] == "disabled", "Creation restriction active")
    pub.require(not pub.api(f"git/matching-refs/tags/{tag}"), "Conflicting tag")
    latest = pub.api("releases/latest")
    pub.require(
        latest["immutable"]
        and bool(re.fullmatch(VERSION, latest["tag_name"]))
        and tuple(map(int, tag[1:].split("."))) > tuple(map(int, latest["tag_name"][1:].split("."))),
        "Expected a newer distribution",
    )
    pub.current(source)
    subprocess.run(
        [
            "gh",
            "release",
            "create",
            tag,
            "--repo",
            pub.REPO,
            "--target",
            source,
            "--draft",
            "--title",
            title,
            "--notes",
            body,
            *map(str, sorted(assets.iterdir())),
        ],
        check=True,
    )
