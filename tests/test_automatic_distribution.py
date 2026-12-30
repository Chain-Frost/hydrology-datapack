"""Offline one-merge release tests with an invented complete profile."""

import base64
import json
from copy import deepcopy
from datetime import date
from pathlib import Path
from typing import BinaryIO
from unittest.mock import Mock
from zipfile import ZipFile

import pytest
from test_direct_download import VIEWER
from test_source_notices import bind_notice, public_stage

from tools.contract import INSTALL_RECEIPT, Manifest, file_digest, parse_manifest
from tools.preparation import distribution as preparation
from tools.preparation import request_release
from tools.preparation.build_pack import build_pack
from tools.preparation.direct_download import WA, write_direct
from tools.preparation.distribution import COMPLETE, PREBURST_IDS, PROFILE, prepare
from tools.preparation.source_notices import render_notice_index
from tools.verification import distribution as dist
from tools.verification import release as pub

TAG = "v1.4.0"
DATA: pub.Record = dict(
    publish=TAG,
    artifact_id=42,
    sha256="a" * 64,
    summary="Example change",
    evidence=f"https://github.com/{pub.REPO}/issues/42",
)


def stage(staged: Path, profile: str) -> Manifest:
    manifest = public_stage(staged)
    manifest["profile"] = profile
    exemplar = manifest["resources"][0]
    if profile == COMPLETE:
        # Add 25 distinct logical resources and the required WA data path.
        manifest["resources"].extend(deepcopy(exemplar) for _ in range(26))
        for index, item in enumerate(manifest["resources"][1:], 1):
            item["id"] = f"synthetic.signal{index}"
        wa = manifest["resources"][-1]
        wa.update(path=WA, format="netcdf", crs="EPSG:4283")
        path = staged / WA
        path.parent.mkdir()
        path.write_bytes(b"fictional grid")
        manifest["files"][WA] = file_digest(path)
    else:
        manifest["pack_version"] = "1.0.1"
        manifest["resources"] = [deepcopy(exemplar) for _ in PREBURST_IDS]
        for resource, name in zip(manifest["resources"], sorted(PREBURST_IDS), strict=True):
            resource.update(id=name, schema="gsam.preburst-v1", units="percent of burst")
    evidence = exemplar["verification"]["evidence"]
    evidence_path = staged / evidence
    record = evidence_path.read_bytes()
    evidence_path.write_bytes(
        b"\n".join(record.replace(b"synthetic.signal", item["id"].encode()) for item in manifest["resources"])
    )
    manifest["files"][evidence] = file_digest(evidence_path)
    bind_notice(staged, manifest, render_notice_index(staged, manifest))
    return manifest


def build(tmp_path: Path) -> Path:
    archive = tmp_path / "inputs.zip"
    with ZipFile(archive, "x") as z:
        for profile in (COMPLETE, PROFILE):
            staged = tmp_path / profile
            manifest = stage(staged, profile)
            for name in ["manifest.json", *manifest["files"]]:
                z.write(staged / name, profile + "/" + name)
        z.writestr("pmp-gis.qgs", VIEWER)
    assets = tmp_path / "output"
    prepare(archive, tmp_path, assets, TAG[1:])
    return assets


def test_generated_distribution(tmp_path: Path) -> None:
    assets = build(tmp_path)
    items = dist.inventory(assets)
    name = dist.asset_name(TAG[1:])
    assert set(items) == {name, "checksums.json"}
    assert items[name]["sha256"] in dist.notes(DATA, items)
    assert json.loads((assets / "checksums.json").read_bytes()) == {name: items[name]}
    with ZipFile(assets / name) as archive:
        assert b"1.4.0" in archive.read("README.txt")
        assert not any(n.endswith(".zip") for n in archive.namelist())
        assert b"./registry/1.0.0/complete/resources/signal.json" in archive.read("pmp-gis.qgs")
        for cfg, profile, version in (("project.json", COMPLETE, "1.0.0"), ("preburst.json", PROFILE, "1.0.1")):
            project = json.loads(archive.read(cfg))
            root = project["data_root"]
            (index,) = project["indices"]
            receipt = archive.read(f"{root}/{version}/{profile}/{INSTALL_RECEIPT}")
            assert archive.read(index["path"]) == receipt
            manifest = archive.read(f"{root}/{version}/{profile}/manifest.json")
            assert manifest == (tmp_path / profile / "manifest.json").read_bytes()
    with ZipFile(tmp_path / "inputs.zip", "a") as archive:
        archive.writestr("../unexpected", "oops")
    work = tmp_path / "again"
    work.mkdir()
    with pytest.raises(RuntimeError, match="Unexpected"):
        prepare(tmp_path / "inputs.zip", work, work / "output", "1.4.0")


def test_request(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    path = Path(dist.PREFIX + "v1.4.0.json")
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(DATA))
    assert dist.request(path) == DATA
    for invalid in (
        dict(publish="v1.3.0"),
        dict(artifact_id=True),
        dict(sha256="bad"),
        dict(evidence="other"),
        dict(extra=1),
    ):
        path.write_text(json.dumps(DATA | invalid))
        with pytest.raises(RuntimeError):
            dist.request(path)


def test_compare_preview(monkeypatch: pytest.MonkeyPatch) -> None:
    digest = "a" * 64
    preview = dict(name="preview-42-1-" + digest, expired=False)
    api: dict[str, pub.Record] = {
        "actions/runs/1/artifacts": dict(artifacts=[dict(name="distribution-2-" + digest, expired=False)]),
        "actions/workflows/contract.yml/runs?event=pull_request&head_sha=head": dict(
            workflow_runs=[
                dict(
                    id=2,
                    run_attempt=1,
                    head_sha="head",
                    head_repository=dict(full_name=pub.REPO),
                    pull_requests=[],
                    conclusion="success",
                )
            ]
        ),
        "actions/runs/2/artifacts": dict(artifacts=[preview]),
    }
    monkeypatch.setattr(pub, "api", api.__getitem__)
    run = dict(id=1, run_attempt=2, head_sha="merge")
    pr = dict(head=dict(sha="head"), number=42)
    assert dist.candidate(DATA, run, pr)["inventory_sha256"] == digest
    preview["name"] = "preview-42-1-" + "b" * 64
    with pytest.raises(RuntimeError, match="differs"):
        dist.candidate(DATA, run, pr)


@pytest.mark.parametrize("existing", [True, False])
def test_stage_without_replacement(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, existing: bool) -> None:
    assets = build(tmp_path)
    with ZipFile(tmp_path / "ci.zip", "w") as archive:
        for path in assets.iterdir():
            archive.write(path, path.name)
    record: pub.Record = dict(
        tag=TAG,
        source="merge",
        request=DATA,
        artifact={"digest": "abc"},
        inventory_sha256=dist.fingerprint(dist.inventory(assets)),
    )
    name = dist.asset_name(TAG[1:])
    match = [dict(id=17, assets=[dict(name=name, id=1)])]
    monkeypatch.setattr(dist, "fetch", Mock())
    monkeypatch.setattr(dist, "matching_releases", Mock(side_effect=[match] if existing else [[], [], match]))
    sleep = Mock()
    monkeypatch.setattr(dist.time, "sleep", sleep)
    create = Mock()
    monkeypatch.setattr(dist, "create_draft", create)
    monkeypatch.setattr(pub, "current", Mock())
    monkeypatch.setattr(pub, "guards", Mock())
    check = Mock()
    monkeypatch.setattr(pub, "state", check)
    dist.stage(record, tmp_path)
    assert record["release_id"] == 17 and len(record["assets"]) == 1
    assert create.call_count == sleep.call_count == int(not existing)
    if not existing:
        (upload,) = create.call_args.args[-1].iterdir()
        assert upload.name == name
    check.assert_called_once_with(record)


def test_calendar_tag() -> None:
    tags = ["v1.4.0", "v26.12.30.7", "v26.12.30.12"]
    assert dist.next_tag(date(2026, 12, 30), tags) == "v26.12.30.13"
    assert dist.next_tag(date(2026, 12, 31), tags) == "v26.12.31.1"
    assert dist.valid_tag("v1.4.0")
    assert dist.valid_tag("v28.2.29.1")
    assert not dist.valid_tag("v26.2.29.1")
    assert not dist.valid_tag("v26.12.30.0")
    assert dist.asset_name("26.12.31.1") == "hydrology-datapack-26.12.31.1-complete.zip"


def test_owner_request(monkeypatch: pytest.MonkeyPatch) -> None:
    tag = "v26.12.31.1"
    monkeypatch.setattr(request_release, "allocate_tag", Mock(return_value=tag))
    monkeypatch.setattr(pub.sys, "argv", ["request_release", "42", DATA["evidence"], DATA["summary"]])
    monkeypatch.setattr(pub.subprocess, "check_output", Mock(return_value=json.dumps(dict(id=pub.OWNER))))
    monkeypatch.setattr(pub, "guards", Mock())
    settings: pub.Record = {
        "immutable-releases": dict(enabled=False),
        "rulesets/28281885": dict(enforcement="disabled"),
        "actions/artifacts/42": dict(expired=False, digest="sha256:" + DATA["sha256"]),
        "git/ref/heads/main": dict(object=dict(sha="main")),
    }
    monkeypatch.setattr(pub, "api", settings.__getitem__)
    send = Mock(return_value=dict(html_url="url"))
    monkeypatch.setattr(request_release, "send", send)
    with pytest.raises(RuntimeError, match="Immutable"):
        request_release.main()
    send.assert_not_called()
    settings["immutable-releases"]["enabled"] = True
    request_release.main()
    ref, change, pr = send.call_args_list
    assert ref.kwargs["sha"] == "main" and pr.kwargs["base"] == "main"
    assert change.args == ("contents/" + dist.PREFIX + tag + ".json", "PUT")
    assert json.loads(base64.b64decode(change.kwargs["content"])) == dict(DATA, publish=tag)


def test_local_donor_replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    expected = build(tmp_path)
    donors = tmp_path / "donors"
    baseline = tmp_path / COMPLETE
    manifest = parse_manifest((baseline / "manifest.json").read_bytes())
    _, baseline_index = build_pack(baseline, donors)
    supplement, preburst_index = build_pack(tmp_path / PROFILE, tmp_path / "supplement")
    supplement = supplement.rename(donors / supplement.name)
    preburst_index = preburst_index.rename(donors / preburst_index.name)
    direct = donors / "baseline-direct.zip"
    write_direct(direct, baseline, manifest, VIEWER)
    records = {
        "v1.3.0": {"assets": [dict(name=path.name, **file_digest(path)) for path in (direct, baseline_index)]},
        "v1.3.1": {"assets": [dict(name=path.name, **file_digest(path)) for path in (supplement, preburst_index)]},
    }
    monkeypatch.setattr(pub, "load_record", records.__getitem__)
    output = tmp_path / "replayed"
    stage_source = tmp_path / "restaged"
    monkeypatch.setattr(
        pub.sys,
        "argv",
        ["distribution", "--replay", str(donors), str(output), TAG[1:], "--stage-source", str(stage_source)],
    )
    preparation.main()
    assert dist.inventory(output) == dist.inventory(expected)
    for profile in (COMPLETE, PROFILE):
        original = tmp_path / profile
        assert {
            path.relative_to(original).as_posix(): file_digest(path) for path in original.rglob("*") if path.is_file()
        } == {
            path.relative_to(stage_source / profile).as_posix(): file_digest(path)
            for path in (stage_source / profile).rglob("*")
            if path.is_file()
        }
    assert (stage_source / "pmp-gis.qgs").read_bytes() == VIEWER

    output = tmp_path / "rejected"
    # Preserve the donor's size so only the content pin can detect the change.
    original_bytes = preburst_index.read_bytes()
    preburst_index.write_bytes(b"!" + original_bytes[1:])
    with pytest.raises(RuntimeError, match=f"Changed donor: {preburst_index.name}"):
        preparation.replay(donors, tmp_path / "invalid-work", output, TAG[1:])
    assert not output.exists()


@pytest.mark.parametrize(
    "defect,message",
    [
        ("extra", "Expected a ZIP and its CI inventory"),
        ("unsafe", "Invalid asset path"),
        ("fingerprint", "Changed CI assets"),
        ("inventory", "Unexpected files"),
        ("checksums", "CI checksum record differs"),
    ],
)
def test_changed_ci_artifact_cannot_stage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str, message: str
) -> None:
    filename = dist.asset_name(TAG[1:])
    payload = tmp_path / filename
    payload.write_bytes(b"invented archive")
    checksum = {filename: file_digest(payload)} if defect != "checksums" else {}
    checksum_path = tmp_path / "checksums.json"
    checksum_path.write_text(json.dumps(checksum), encoding="utf-8")
    names = {filename: payload, "checksums.json": checksum_path}
    if defect == "unsafe":
        names["../escaped"] = names.pop(filename)
    elif defect == "inventory":
        names["other.zip"] = names.pop(filename)
    with ZipFile(tmp_path / "ci.zip", "w") as archive:
        for name, path in names.items():
            archive.write(path, name)
        if defect == "extra":
            archive.writestr("extra.zip", b"unreviewed")
    inventory = {name: dict(file_digest(path)) for name, path in names.items()}
    record: pub.Record = {
        "tag": TAG,
        "source": "merge",
        "request": DATA,
        "artifact": {"digest": "sha256:" + "b" * 64},
        "inventory_sha256": "a" * 64 if defect == "fingerprint" else dist.fingerprint(inventory),
    }
    create = Mock()
    monkeypatch.setattr(dist, "fetch", Mock())
    monkeypatch.setattr(dist, "create_draft", create)
    monkeypatch.setattr(pub, "guards", create)
    with pytest.raises(RuntimeError, match=message):
        dist.stage(record, tmp_path)
    create.assert_not_called()
    assert not (tmp_path / "escaped").exists()


@pytest.mark.parametrize("defect", ["expired", "pin", "download", "none"])
def test_artifact_fetch_pins_metadata_and_bytes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str) -> None:
    source = tmp_path / "source.zip"
    source.write_bytes(b"expected")
    expected = file_digest(source)["sha256"]
    target = tmp_path / "fetched.zip"
    artifact = {"id": 42, "expired": defect == "expired", "digest": "sha256:" + expected}

    def download(_args: list[str], *, stdout: BinaryIO, check: bool) -> None:
        assert check
        stdout.write(b"tampered" if defect == "download" else source.read_bytes())

    fetch = Mock(side_effect=download)
    monkeypatch.setattr(pub.subprocess, "run", fetch)
    if defect == "none":
        dist.fetch(artifact, target, expected)
        assert target.read_bytes() == source.read_bytes()
    else:
        with pytest.raises(
            RuntimeError, match="Artifact download differs" if defect == "download" else "Artifact pin changed"
        ):
            dist.fetch(artifact, target, "a" * 64 if defect == "pin" else expected)
        assert fetch.call_count == int(defect == "download")


@pytest.mark.parametrize(
    "defect,message",
    [
        ("restriction", "Creation restriction active"),
        ("tag", "Conflicting tag"),
        ("empty", "Expected a newer distribution"),
        ("mutable", "Expected a newer distribution"),
        ("older", "Expected a newer distribution"),
        ("main", "Superseded main commit"),
        ("none", ""),
    ],
)
def test_create_draft_requires_unchanged_public_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str, message: str
) -> None:
    asset = tmp_path / "complete.zip"
    asset.touch()
    state: dict[str, object] = {
        "rulesets/28281885": {"enforcement": "active" if defect == "restriction" else "disabled"},
        f"git/matching-refs/tags/{TAG}": [{"ref": f"refs/tags/{TAG}"}] if defect == "tag" else [],
        "git/ref/heads/main": {"object": {"sha": "moved" if defect == "main" else "merge"}},
    }
    public = {
        "draft": False,
        "prerelease": False,
        "immutable": defect != "mutable",
        "tag_name": "v1.5.0" if defect == "older" else "v1.3.0",
    }
    monkeypatch.setattr(pub, "api", state.__getitem__)
    monkeypatch.setattr(
        pub.subprocess, "check_output", Mock(return_value=json.dumps([[] if defect == "empty" else [public]]))
    )
    run = Mock()
    monkeypatch.setattr(pub.subprocess, "run", run)
    if message:
        with pytest.raises(RuntimeError, match=message):
            dist.create_draft(TAG, "merge", "Title", "Notes", tmp_path)
        run.assert_not_called()
    else:
        dist.create_draft(TAG, "merge", "Title", "Notes", tmp_path)
        run.assert_called_once_with(
            [
                "gh",
                "release",
                "create",
                TAG,
                "--repo",
                pub.REPO,
                "--target",
                "merge",
                "--draft",
                "--title",
                "Title",
                "--notes",
                "Notes",
                str(asset),
            ],
            check=True,
        )


@pytest.mark.parametrize("defect", ["none", "skip", "mixed", "untrusted"])
def test_preparation_checks_ci_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str) -> None:
    assets = build(tmp_path)
    source = tmp_path / "inputs.zip"
    path = dist.PREFIX + f"{TAG}.json"
    release = tmp_path / path
    release.parent.mkdir(parents=True)
    release.write_text(json.dumps(DATA), encoding="utf-8")
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"base": {"sha": "base"}}}), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary"))
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path / "result"))
    monkeypatch.setattr(pub.sys, "argv", ["distribution"])
    diff = {"skip": "README.md", "mixed": f"{path}\nREADME.md"}.get(defect, path)
    monkeypatch.setattr(
        pub.subprocess,
        "check_output",
        Mock(return_value=diff),
    )
    state = {
        "actions/artifacts/42": {"workflow_run": {"id": 12}},
        "actions/runs/12": {
            "head_repository": {"full_name": pub.REPO},
            "head_branch": "other" if defect == "untrusted" else "main",
            "event": "workflow_dispatch",
            "conclusion": "success",
        },
    }
    monkeypatch.setattr(pub, "api", state.__getitem__)

    def fetch(_artifact: pub.Record, target: Path, digest: str) -> None:
        assert digest == DATA["sha256"]
        target.write_bytes(source.read_bytes())

    download = Mock(side_effect=fetch)
    monkeypatch.setattr(dist, "fetch", download)
    if defect in {"mixed", "untrusted"}:
        with pytest.raises(RuntimeError, match="Release PR must add only|Require successful main preparation"):
            preparation.main()
    else:
        preparation.main()
    assert download.call_count == int(defect == "none")
    assert (tmp_path / "build/distribution").exists() == (defect == "none")
    if defect == "none":
        assert dist.inventory(tmp_path / "build/distribution") == dist.inventory(assets)
        expected = dist.fingerprint(dist.inventory(assets))
        assert (tmp_path / "result").read_text(encoding="utf-8") == f"inventory={expected}\n"
