"""One owner merge releases the reviewed output of read-only Datapack CI."""

import hashlib
import json
import re
import shutil
import subprocess
import time
from datetime import date
from pathlib import Path
from zipfile import ZipFile

from tools.verification import release as pub

PREFIX = ".github/distributions/"
LEGACY = r"v(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


CALENDAR = r"v([1-9][0-9])\.([1-9][0-9]?)\.([1-9][0-9]?)\.([1-9][0-9]*)"
VERSION = rf"(?:{LEGACY}|{CALENDAR})"


def valid_tag(tag: str) -> bool:
    """Accept historical distributions and real Perth calendar dates."""
    if re.fullmatch(LEGACY, tag):
        return True
    match = re.fullmatch(CALENDAR, tag)
    if not match:
        return False
    year, month, day, _ = map(int, match.groups())
    try:
        date(2000 + year, month, day)
    except ValueError:
        return False
    return True


def next_tag(today: date, tags: list[str]) -> str:
    """Reserve the next daily revision after release, draft and tag history."""
    latest = (today.year % 100, today.month, today.day, 0)
    for tag in tags:
        if re.fullmatch(CALENDAR, tag):
            pub.require(valid_tag(tag), "Invalid calendar history")
            year, month, day, revision = _version(tag)
            latest = max(latest, (year, month, day, revision))
    y, m, d, n = latest
    return f"v{y}.{m}.{d}.{n + 1}"


def unique(pairs: list[tuple[str, object]]) -> pub.Record:
    """Decode request object pairs and reject duplicate keys."""
    pub.require(len(pairs) == len(dict(pairs)), "Duplicate request fields")
    return dict(pairs)


def request(path: Path) -> pub.Record:
    """Read and validate the checked-in release request."""
    tag = path.stem
    pub.require(
        path.as_posix() == PREFIX + tag + ".json"
        and valid_tag(tag)
        and not path.is_symlink()
        and not path.parent.is_symlink(),
        "Expected a regular versioned distribution request",
    )
    data: pub.Record = json.loads(path.read_bytes(), object_pairs_hook=unique)
    validate(data, tag)
    return data


def validate(data: pub.Record, tag: str) -> None:
    """Check a complete distribution request against the specified tag."""
    pub.require(
        valid_tag(tag)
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
    """Download the selected build artifact and check its digest."""
    pub.require(not artifact["expired"] and artifact["digest"] == "sha256:" + digest, "Artifact pin changed")
    with target.open("xb") as out:
        subprocess.run(
            ["gh", "api", f"repos/{pub.REPO}/actions/artifacts/{artifact['id']}/zip"], stdout=out, check=True
        )
    pub.require(pub.file_hash(target) == digest, "Artifact download differs")


def inventory(assets: Path) -> dict[str, pub.Record]:
    """Record distribution asset names, lengths and digests."""
    return {p.name: {"sha256": pub.file_hash(p), "bytes": p.stat().st_size} for p in sorted(assets.iterdir())}


def fingerprint(items: dict[str, pub.Record]) -> str:
    """Hash the canonical distribution asset inventory."""
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


def asset_name(version: str) -> str:
    """Return the complete distribution filename for a version."""
    return f"hydrology-datapack-{version}-complete.zip"


def notes(data: pub.Record, items: dict[str, pub.Record]) -> str:
    """Render draft release notes from the request and verified asset inventory."""
    tag = data["publish"]
    archive = asset_name(tag[1:])
    pub.require(set(items) == {archive, "checksums.json"}, "Unexpected files")
    url = f"https://github.com/{pub.REPO}/releases/download/{tag}/{archive}"
    item = items[archive]
    return f"""[**Download the complete Hydrology Datapack**]({url}) ({item["bytes"]:,} bytes)

{data["summary"]} [Review and scope]({data["evidence"]}).

SHA-256 `{item["sha256"]}`

Extract once into an empty directory. Open `pmp-gis.qgs` there.
The archive includes the 27 baseline resources and nine GSAM pre-burst series.
Both sets retain their own manifests, source notices and verification records under `registry/`.

### PMP Toolkit

From the extracted directory, verify the ready-to-use registry with a compatible Toolkit.

```sh
pmp-toolkit data verify --config project.json
```

Use `project.json` for the baseline. Verify the GSAM pre-burst profile with
`pmp-toolkit data verify --config preburst.json`. See the enclosed `README.txt`
for the GSAM pre-burst export arguments. Both selections work offline.
"""


def candidate(data: pub.Record, run: pub.Record, pr: pub.Record) -> pub.Record:
    """Bind the release request to the build run and pull request evidence."""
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
    """Stage the reviewed distribution artifacts for verification."""
    tag = record["tag"]
    source = record["source"]
    artifact = record.pop("artifact")
    package = folder / "ci.zip"
    fetch(artifact, package, artifact["digest"].removeprefix("sha256:"))
    assets = folder / "assets"
    assets.mkdir()
    with ZipFile(package) as archive:
        pub.require(len(archive.infolist()) == 2, "Expected a ZIP and its CI inventory")
        for member in archive.infolist():
            pub.require(bool(re.fullmatch("[a-z0-9][a-z0-9.-]+", member.filename)), "Invalid asset path")
            with archive.open(member) as src, (assets / member.filename).open("xb") as out:
                shutil.copyfileobj(src, out)
    items = inventory(assets)
    pub.require(fingerprint(items) == record["inventory_sha256"], "Changed CI assets")
    body = notes(record["request"], items)
    name = asset_name(tag[1:])
    pub.require(
        json.loads((assets / "checksums.json").read_bytes()) == {name: items[name]},
        "CI checksum record differs",
    )
    (assets / "checksums.json").unlink()
    items = {name: items[name]}
    title = f"Hydrology Datapack {tag}"
    pub.guards()
    pub.current(source)
    matches = matching_releases(tag)
    if not matches:
        create_draft(tag, source, title, body, assets)
        matches = matching_releases(tag)
        for delay in (1, 2, 4, 8):
            if release_inventory_visible(matches, items):
                break
            time.sleep(delay)
            matches = matching_releases(tag)
    pub.require(len(matches) == 1, "Expected one release by tag")
    (release,) = matches
    pub.require(release_inventory_visible(matches, items), "Draft inventory missing or incomplete")
    ids = {a["name"]: a["id"] for a in release["assets"]}
    record.update(
        title=title,
        release_id=release["id"],
        notes_sha256=hashlib.sha256(body.encode()).hexdigest(),
        assets=[dict(name=n, id=ids[n], **item) for n, item in items.items()],
    )
    pub.state(record)


def release_inventory_visible(releases: list[pub.Record], items: dict[str, pub.Record]) -> bool:
    """Check whether the release listing contains the complete asset inventory."""
    pub.require(len(releases) <= 1, "Duplicate releases by tag")
    if not releases:
        return False
    assets = releases[0]["assets"]
    return len(assets) == len(items) and {a["name"] for a in assets} == set(items)


def releases() -> list[pub.Record]:
    """Retrieve the repository release listing."""
    pages: list[list[pub.Record]] = json.loads(
        subprocess.check_output(["gh", "api", "--paginate", "--slurp", f"repos/{pub.REPO}/releases?per_page=100"])
    )
    return [release for page in pages for release in page]


def matching_releases(tag: str) -> list[pub.Record]:
    """Select existing releases for the exact tag."""
    return [release for release in releases() if release["tag_name"] == tag]


def _version(tag: str) -> tuple[int, ...]:
    return tuple(map(int, tag[1:].split(".")))


def create_draft(tag: str, source: str, title: str, body: str, assets: Path) -> None:
    """Create a draft at the reviewed commit with the staged assets."""
    pub.require(pub.api("rulesets/28281885")["enforcement"] == "disabled", "Creation restriction active")
    pub.require(
        not any(r["ref"] == "refs/tags/" + tag for r in pub.api(f"git/matching-refs/tags/{tag}")),
        "Conflicting tag",
    )
    public = [
        release
        for release in releases()
        if not release["draft"] and not release["prerelease"] and re.fullmatch(VERSION, release["tag_name"])
    ]
    pub.require(
        bool(public) and all(r["immutable"] and _version(tag) > _version(r["tag_name"]) for r in public),
        "Expected a newer distribution than the immutable public versions",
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
