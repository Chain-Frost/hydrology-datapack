"""Offline one-merge release tests with an invented complete profile."""

import base64
import json
from pathlib import Path
from unittest.mock import Mock
from zipfile import ZipFile

import pytest
from test_direct_download import VIEWER
from test_source_notices import bind_notice, public_stage

from tools.preparation import request_release
from tools.preparation.distribution import prepare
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


def build(tmp_path: Path) -> Path:
    staged = tmp_path / "data"
    manifest = public_stage(staged)
    manifest["profile"] = "complete"
    bind_notice(staged, manifest, render_notice_index(staged, manifest))
    archive = tmp_path / "inputs.zip"
    with ZipFile(archive, "x") as z:
        for name in ["manifest.json", *manifest["files"]]:
            z.write(staged / name, name)
        z.writestr("pmp-gis.qgs", VIEWER)
    assets = tmp_path / "output"
    prepare(archive, tmp_path, assets, TAG[1:])
    return assets


def test_generated_distribution(tmp_path: Path) -> None:
    assets = build(tmp_path)
    items = dist.inventory(assets)
    notes = dist.notes(DATA, items)
    assert len(items) == 5 and all(i["sha256"] in notes for i in items.values())
    project = json.loads((assets / "project.json").read_bytes())
    index = project["indices"][0]
    assert index["sha256"] == items[index["path"]]["sha256"]
    assert json.loads((assets / "checksums.json").read_bytes()) == {
        k: v for k, v in items.items() if k != "checksums.json"
    }
    with ZipFile(assets / "hydrology-datapack-1.4.0-direct.zip") as archive:
        assert b"1.4.0" in archive.read("README.txt")
        assert not any(n.endswith(".zip") for n in archive.namelist())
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
    match = [dict(id=17, assets=[dict(name=p.name, id=i) for i, p in enumerate(assets.iterdir(), 1)])]
    monkeypatch.setattr(dist, "fetch", Mock())
    monkeypatch.setattr(dist, "matching_releases", Mock(side_effect=[match] if existing else [[], match]))
    create = Mock()
    monkeypatch.setattr(dist, "create_draft", create)
    monkeypatch.setattr(pub, "current", Mock())
    monkeypatch.setattr(pub, "guards", Mock())
    check = Mock()
    monkeypatch.setattr(pub, "state", check)
    dist.stage(record, tmp_path)
    assert record["release_id"] == 17 and len(record["assets"]) == 5
    assert create.call_count == int(not existing)
    check.assert_called_once_with(record)


def test_owner_request(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pub.sys, "argv", ["request_release", TAG, "42", DATA["evidence"], DATA["summary"]])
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
    assert change.args == ("contents/" + dist.PREFIX + TAG + ".json", "PUT")
    assert json.loads(base64.b64decode(change.kwargs["content"])) == DATA
