"""Exercise the real release verifier with synthetic API responses and no network."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

import pytest

from tools.verification import release as pub

HEAD = "a" * 40
BASE = "b" * 40
TAG = "v1.3.0"
PATH = f".github/approvals/{TAG}.json"


def ci(sha: str) -> pub.Record:
    return dict(
        path=".github/workflows/contract.yml",
        event="push",
        head_branch="main",
        head_sha=sha,
        head_repository={"full_name": pub.REPO},
        status="completed",
        conclusion="success",
        id=12,
        run_attempt=1,
    )


@pytest.fixture
def context(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    record = pub.load_record(TAG)
    assert record["release_id"] == 489735918 and len(record["assets"]) == 5
    source = record["source"]
    event = tmp_path / "event"
    event.write_text(json.dumps({"workflow_run": ci(HEAD)}))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_run")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_REPOSITORY", pub.REPO)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    shutil.copytree(pub.ROOT / ".github/releases", tmp_path / ".github/releases")
    monkeypatch.setattr(pub, "ROOT", tmp_path)
    (tmp_path / PATH).parent.mkdir()
    (tmp_path / PATH).write_text(
        json.dumps(
            {
                "parent": BASE,
                "publish": TAG,
                "immutable_releases_checked": True,
                "tag_immutability_no_bypass_checked": True,
                "record_sha256": pub.file_hash(tmp_path / ".github/releases/v1.3.0.json"),
            }
        )
    )
    api: dict[str, Any] = {
        f"commits/{HEAD}": {"parents": [{"sha": BASE}], "files": [{"filename": PATH, "status": "added"}]},
        "git/ref/heads/main": {"object": {"sha": HEAD}},
        "actions/runs/12": ci(HEAD),
        f"commits/{HEAD}/pulls": [{"merge_commit_sha": HEAD, "number": 42, "merged_at": "today"}],
        "pulls/42": {
            "merged": True,
            "merge_commit_sha": HEAD,
            "merged_by": {"id": pub.OWNER},
            "user": {"id": pub.OWNER},
            "changed_files": 1,
            "head": {"repo": {"full_name": pub.REPO}},
            "base": {"ref": "main"},
        },
        f"compare/{source}...{HEAD}": {"status": "ahead"},
        f"actions/jobs/{record['staging_job']}": dict(
            run_id=record["staging_run"],
            head_sha=source,
            conclusion="success",
            run_attempt=1,
            steps=[dict(name=record["staging_step"], conclusion="success")],
        ),
        f"actions/runs/{record['ci_run']}": ci(source),
        f"actions/runs/{record['staging_run']}": dict(
            ci(source), event="workflow_run", path=".github/workflows/direct-130.yml"
        ),
    }
    monkeypatch.setattr(pub, "api", api.__getitem__)
    monkeypatch.setattr(pub.subprocess, "check_output", Mock(return_value=HEAD))
    return api


def test_selector(context: dict[str, Any], tmp_path: Path) -> None:
    assert pub.select(HEAD) == pub.load_record(TAG)
    (tmp_path / PATH).write_text("{}")
    with pytest.raises(RuntimeError, match="Approval"):
        pub.select(HEAD)
    context[f"commits/{HEAD}"]["files"] = [{"filename": "README.md", "status": "modified"}]
    assert pub.select(HEAD) is None


@pytest.mark.parametrize(
    "name,value",
    [
        ("event", "pull_request"),
        ("event", "workflow_dispatch"),
        ("head_repository", {"full_name": "fork"}),
        ("head_branch", "topic"),
        ("head_sha", BASE),
        ("conclusion", "failure"),
        ("status", "queued"),
        ("path", ".github/workflows/other.yml"),
        ("run_attempt", 2),
    ],
)
def test_untrusted_run(context: dict[str, Any], name: str, value: Any) -> None:
    context["actions/runs/12"][name] = value
    with pytest.raises(RuntimeError):
        pub.select(HEAD)


@pytest.mark.parametrize(
    "defect", ["mixed", "modified", "moved", "not-owner", "fork", "unrelated", "ci", "staging", "notes"]
)
def test_approval_drift(context: dict[str, Any], defect: str, tmp_path: Path) -> None:
    record = pub.load_record(TAG)
    files = context[f"commits/{HEAD}"]["files"]
    if defect == "mixed":
        files.append({"filename": "other"})
    elif defect == "modified":
        files[0]["status"] = "modified"
    elif defect == "moved":
        context["git/ref/heads/main"]["object"]["sha"] = BASE
    elif defect == "not-owner":
        context["pulls/42"]["merged_by"]["id"] = 0
    elif defect == "fork":
        context["pulls/42"]["head"]["repo"]["full_name"] = "fork"
    elif defect == "unrelated":
        context[f"compare/{record['source']}...{HEAD}"]["status"] = "diverged"
    elif defect == "ci":
        context[f"actions/runs/{record['ci_run']}"]["conclusion"] = "failure"
    elif defect == "staging":
        context[f"actions/runs/{record['staging_run']}"]["head_sha"] = BASE
    else:
        (tmp_path / ".github/releases/v1.3.0.md").write_text("edited")
    with pytest.raises(RuntimeError):
        pub.select(HEAD)


class Service:
    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.record = pub.load_record(TAG)
        self.commands: list[list[str]] = []
        self.damage = ""
        self.patches = 0
        self.duplicate = False
        self.assets: list[pub.Record] = []
        self.refs: list[pub.Record] = []
        self.release: pub.Record = dict(
            id=489735918,
            tag_name=TAG,
            name=self.record["title"],
            target_commitish=self.record["source"],
            body=(pub.ROOT / ".github/releases/v1.3.0.md").read_bytes().decode(),
            draft=True,
            immutable=False,
            published_at=None,
            prerelease=False,
            assets=self.assets,
        )
        for item in self.record["assets"]:
            data = item["name"].encode()
            item.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            self.assets.append(
                dict(
                    id=item["id"],
                    name=item["name"],
                    size=len(data),
                    digest="sha256:" + item["sha256"],
                    state="uploaded",
                )
            )
        self.api: dict[str, Any] = {
            "releases/489735918": self.release,
            f"git/matching-refs/tags/{TAG}": self.refs,
            "git/ref/heads/main": {"object": {"sha": HEAD}},
            "rulesets/28281885": {"enforcement": "disabled"},
            "rulesets/28281884": self.rule("tag", "refs/tags/v*", ["deletion", "update", "non_fast_forward"]),
            "rulesets/28281882": self.rule(
                "branch",
                "refs/heads/main",
                ["deletion", "non_fast_forward", "pull_request", "required_linear_history", "required_status_checks"],
            ),
        }
        monkeypatch.setattr(pub, "api", self.api.__getitem__)
        monkeypatch.setattr(pub.subprocess, "check_output", self.pages)
        monkeypatch.setattr(pub.subprocess, "run", self.run)

    @staticmethod
    def rule(target: str, pattern: str, kinds: list[str]) -> pub.Record:
        return dict(
            target=target,
            enforcement="active",
            conditions={"ref_name": {"include": [pattern], "exclude": []}},
            rules=[{"type": k} for k in kinds],
        )

    def pages(self, cmd: list[str]) -> bytes:
        assert "--paginate" in cmd
        return json.dumps([[self.release]] * (2 if self.duplicate else 1)).encode()

    def finish(self) -> None:
        self.release.update(draft=False, immutable=True, published_at="today")
        self.refs.append({"ref": "refs/tags/" + TAG, "object": {"type": "commit", "sha": self.record["source"]}})

    def run(self, cmd: list[str], **kwargs: Any) -> None:
        self.commands.append(cmd)
        if "PATCH" in cmd:
            arguments = [f"repos/{pub.REPO}/releases/489735918", "-F", "draft=false"]
            if "request" in self.record:
                arguments.extend(["-f", "make_latest=true"])
            assert cmd[4:] == arguments
            self.patches += 1
            self.finish()
        elif cmd[0] == "curl":
            path = Path(cmd[-2])
            path.write_bytes(b"bad" if self.damage == "public" else path.name.encode())
        elif cmd[1] == "api":
            asset = next(a for a in self.assets if cmd[-1].endswith("/" + str(a["id"])))
            kwargs["stdout"].write(b"bad" if self.damage == "draft" else asset["name"].encode())
            if self.damage == "race":
                self.damage = ""
                self.finish()
        else:
            assert cmd[1] == "release" and cmd[2] in ("verify", "verify-asset")
            if self.damage == "attestation":
                raise RuntimeError("No attestation")


@pytest.fixture
def service(monkeypatch: pytest.MonkeyPatch) -> Service:
    return Service(monkeypatch)


def test_publish_and_resume(service: Service, tmp_path: Path) -> None:
    pub.publish(service.record, HEAD, tmp_path)
    assert service.patches == 1
    assert sum("verify-asset" in cmd for cmd in service.commands) == 5
    tmp_path = tmp_path / "retry"
    tmp_path.mkdir()
    pub.publish(service.record, HEAD, tmp_path)
    assert service.patches == 1
    assert sum("verify-asset" in cmd for cmd in service.commands) == 10


@pytest.mark.parametrize("damage", ["public", "attestation"])
def test_interrupted_after_publish(service: Service, tmp_path: Path, damage: str) -> None:
    service.damage = damage
    with pytest.raises(RuntimeError):
        pub.publish(service.record, HEAD, tmp_path)
    service.damage = ""
    tmp_path = tmp_path / "retry"
    tmp_path.mkdir()
    pub.publish(service.record, HEAD, tmp_path)
    assert service.patches == 1


@pytest.mark.parametrize(
    "defect",
    [
        "draft",
        "race",
        "duplicate",
        "owner",
        "main",
        "guard",
        "bypass",
        "extra",
        "missing",
        "replaced",
        "pending",
        "target",
        "tag",
        "title",
        "notes",
        "preview",
        "conflict",
        "mutable",
    ],
)
def test_no_write_on_drift(service: Service, tmp_path: Path, defect: str) -> None:
    service.damage = defect
    if defect == "duplicate":
        service.duplicate = True
    elif defect == "owner":
        service.api["rulesets/28281885"]["enforcement"] = "active"
    elif defect == "main":
        service.api["git/ref/heads/main"]["object"]["sha"] = BASE
    elif defect == "guard":
        service.api["rulesets/28281882"]["enforcement"] = "disabled"
    elif defect == "bypass":
        service.api["rulesets/28281884"]["bypass_actors"] = [{}]
    elif defect == "extra":
        service.assets.append(service.assets[0])
    elif defect == "missing":
        service.assets.pop()
    elif defect == "replaced":
        service.assets[0]["id"] = 1
    elif defect == "pending":
        service.assets[0]["state"] = "open"
    elif defect in ("target", "tag", "title", "notes", "preview"):
        key = {
            "target": "target_commitish",
            "tag": "tag_name",
            "title": "name",
            "notes": "body",
            "preview": "prerelease",
        }[defect]
        service.release[key] = "changed"
    elif defect == "conflict":
        service.refs.append({"ref": "refs/tags/" + TAG, "object": {"sha": BASE}})
    elif defect == "mutable":
        service.finish()
        service.release["immutable"] = False
    with pytest.raises(RuntimeError):
        pub.publish(service.record, HEAD, tmp_path)
    assert service.patches == 0


def test_audit_without_draft_access(context: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    context["git/matching-refs/tags/v1.3.0"] = []
    monkeypatch.setattr(pub.sys, "argv", ["release", "audit", TAG])
    with patch.object(pub.subprocess, "run") as run:
        pub.main()
        run.assert_not_called()


@pytest.mark.parametrize("changed", ["attempt", "step"])
def test_stale_staging_receipt(context: dict[str, Any], changed: str) -> None:
    record = pub.load_record(TAG)
    if changed == "attempt":
        context[f"actions/runs/{record['ci_run']}"]["run_attempt"] = 2
    else:
        context[f"actions/jobs/{record['staging_job']}"]["steps"][0]["conclusion"] = "skipped"
    with pytest.raises(RuntimeError):
        pub.select(HEAD)


def test_explicit_distribution_selection(
    context: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tools.verification import distribution

    path = Path(distribution.PREFIX + "v1.4.0.json")
    monkeypatch.chdir(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps(
            dict(
                publish="v1.4.0",
                artifact_id=123,
                sha256="a" * 64,
                evidence=f"https://github.com/{pub.REPO}/issues/42",
                summary="Update profile",
            )
        )
    )
    files = context[f"commits/{HEAD}"]["files"]
    files[0]["filename"] = path.as_posix()
    candidate = Mock(return_value=dict(tag="v1.4.0"))
    monkeypatch.setattr(distribution, "candidate", candidate)
    assert pub.select(HEAD) == dict(tag="v1.4.0")
    files.append(dict(filename="another", status="added"))
    with pytest.raises(RuntimeError, match="single"):
        pub.select(HEAD)
    files.pop()
    context["pulls/42"]["merged_by"]["id"] = 0
    with pytest.raises(RuntimeError, match="Owner"):
        pub.select(HEAD)
    candidate.assert_called_once()


@pytest.mark.parametrize("latest", [True, False])
def test_distribution_publish_verifies_latest_with_bounded_retries(
    service: Service, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, latest: bool
) -> None:
    service.record["request"] = {}
    results = [0, service.record["release_id"]] if latest else [0] * 5
    api = Mock(side_effect=[{"id": result} for result in results])

    def lookup(path: str) -> Any:
        return api(path) if path == "releases/latest" else service.api[path]

    monkeypatch.setattr(pub, "api", lookup)
    sleep = Mock()
    monkeypatch.setattr(pub.time, "sleep", sleep)
    if latest:
        pub.publish(service.record, HEAD, tmp_path)
    else:
        with pytest.raises(RuntimeError, match="not the latest release"):
            pub.publish(service.record, HEAD, tmp_path)
    assert service.patches == 1
    assert api.call_count == len(results)
    assert [call.args[0] for call in sleep.call_args_list] == ([1] if latest else [1, 2, 4, 8])


def test_public_audit(service: Service, monkeypatch: pytest.MonkeyPatch) -> None:
    service.finish()
    monkeypatch.setattr(pub, "evidence", Mock())
    monkeypatch.setattr(pub, "load_record", Mock(return_value=service.record))
    monkeypatch.setattr(pub.sys, "argv", ["release", "audit", TAG])
    pub.main()
    assert service.patches == 0
    assert [cmd[:3] for cmd in service.commands].count(["gh", "release", "verify-asset"]) == len(service.assets)


@pytest.mark.parametrize("kind", ["select", "no_selection", "wrong_tag", "legacy", "distribution"])
def test_workflow_entrypoint(service: Service, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str) -> None:
    from tools.verification import distribution

    output = tmp_path / "output"
    summary = tmp_path / "summary"
    monkeypatch.setenv("GITHUB_SHA", HEAD)
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("GITHUB_RUN_ID", "13")
    monkeypatch.setenv("APPROVED_TAG", "v1.2.0" if kind == "wrong_tag" else TAG)
    monkeypatch.setattr(pub.sys, "argv", ["release", "select" if kind in {"select", "no_selection"} else "publish"])
    monkeypatch.setattr(pub, "select", Mock(return_value=None if kind == "no_selection" else service.record))
    stage = Mock()
    monkeypatch.setattr(distribution, "stage", stage)
    if kind == "distribution":
        service.record.update(request={}, preview_run=10, staging_run=None)
        service.api["releases/latest"] = {"id": service.record["release_id"]}
    if kind == "wrong_tag":
        with pytest.raises(RuntimeError, match="Selection changed"):
            pub.main()
    else:
        pub.main()
    assert stage.call_count == int(kind == "distribution")
    assert service.patches == int(kind in {"legacy", "distribution"})
    assert output.exists() == (kind == "select")
    assert summary.exists() == (kind in {"legacy", "distribution"})
    if output.exists():
        assert output.read_text(encoding="utf-8") == f"tag={TAG}\n"
    if summary.exists():
        assert f"/releases/tag/{TAG}" in summary.read_text(encoding="utf-8")


def test_release_api_uses_read_only_request(monkeypatch: pytest.MonkeyPatch) -> None:
    command = Mock(return_value=b'{"id": 42}')
    monkeypatch.setattr(pub.subprocess, "check_output", command)
    assert pub.api("releases/42") == {"id": 42}
    command.assert_called_once_with(["gh", "api", "--method", "GET", f"repos/{pub.REPO}/releases/42"])
