"""Publish an independently staged Datapack by ID after a protected approval merge."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

REPO = "Chain-Frost/hydrology-datapack"
OWNER = 178698445
ROOT = Path(__file__).resolve().parents[2]
Record = dict[str, Any]


def require(ok: bool, reason: str) -> None:
    """Raise a release-validation error if the required condition fails."""
    if not ok:
        raise RuntimeError(reason)


def api(path: str) -> Any:
    """Call the GitHub API through the authenticated CLI and decode the result."""
    return json.loads(subprocess.check_output(["gh", "api", "--method", "GET", f"repos/{REPO}/{path}"]))


def file_hash(path: Path) -> str:
    """Return the hexadecimal SHA-256 of a local release file."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_record(tag: str) -> Record:
    """Load the checked-in publication approval record for a tag."""
    require(bool(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag)), "Invalid tag")
    path = ROOT / ".github/releases" / f"{tag}.json"
    record: Record = json.loads(path.read_bytes())
    notes = path.with_suffix(".md").read_bytes()
    require(
        record["tag"] == tag
        and re.fullmatch("[a-f0-9]{40}", record["source"]) is not None
        and hashlib.sha256(notes).hexdigest() == record["notes_sha256"]
        and bool(notes.strip())
        and re.fullmatch(r"[a-z0-9-]+\.yml", record["staging_workflow"]) is not None,
        "Candidate identity or notes differ",
    )
    for key in ("approval", "evidence"):
        require(record[key].startswith(f"https://github.com/{REPO}/issues/"), "Missing reviewed evidence")
    assets: list[Record] = record["assets"]
    require(
        bool(assets) and len(assets) == len({a["id"] for a in assets}) == len({a["name"] for a in assets}),
        "Empty or duplicate inventory",
    )
    for item in assets:
        require(
            re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_.-]*", item["name"]) is not None
            and re.fullmatch("[a-f0-9]{64}", item["sha256"]) is not None
            and type(item["bytes"]) is int
            and item["bytes"] > 0,
            "Invalid asset record",
        )
    for value in (
        record["release_id"],
        record["ci_run"],
        record["staging_run"],
        record["staging_job"],
        record["ci_attempt"],
        record["staging_attempt"],
        *(a["id"] for a in assets),
    ):
        require(type(value) is int and value > 0, "Invalid ID")
    return record


def check_run(run: Record, sha: str, workflow: str, event: str) -> None:
    """Check that a workflow run succeeded for the exact revision and event."""
    require(
        run["path"] == ".github/workflows/" + workflow
        and run["event"] == event
        and run["head_branch"] == "main"
        and run["head_sha"] == sha
        and run["head_repository"]["full_name"] == REPO
        and run["status"] == "completed"
        and run["conclusion"] == "success",
        "Untrusted workflow",
    )


def current(sha: str) -> None:
    """Require the expected source revision to remain current."""
    require(api("git/ref/heads/main")["object"]["sha"] == sha, "Superseded main commit")


def select(sha: str) -> Record | None:
    """Select the publication record bound to the supplied main revision."""
    require(
        os.environ["GITHUB_EVENT_NAME"] == "workflow_run"
        and os.environ["GITHUB_REPOSITORY"] == REPO
        and os.environ["GITHUB_REF"] == "refs/heads/main"
        and subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == sha,
        "Untrusted checkout",
    )
    trigger: Record = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())["workflow_run"]
    check_run(trigger, sha, "contract.yml", "push")
    commit = api(f"commits/{sha}")
    files: list[Record] = commit["files"]
    from tools.verification import distribution

    approvals = [f for f in files if f["filename"].startswith((".github/approvals/", distribution.PREFIX))]
    if not approvals:
        return None
    require(
        len(files) == 1 and len(commit["parents"]) == 1 and approvals[0]["status"] == "added",
        "Approval must be a single new file",
    )
    current(sha)
    live = api(f"actions/runs/{trigger['id']}")
    check_run(live, sha, "contract.yml", "push")
    require(live["run_attempt"] == trigger["run_attempt"], "Obsolete CI attempt")
    (pr,) = [p for p in api(f"commits/{sha}/pulls") if p["merge_commit_sha"] == sha and p["merged_at"]]
    merged = api(f"pulls/{pr['number']}")
    require(
        merged["merged"]
        and merged["merge_commit_sha"] == sha
        and merged["base"]["ref"] == "main"
        and merged["head"]["repo"]["full_name"] == REPO
        and merged["merged_by"]["id"] == OWNER
        and merged["user"]["id"] == OWNER
        and merged["changed_files"] == 1,
        "Owner approval PR required",
    )
    path = Path(approvals[0]["filename"])
    if approvals[0]["filename"].startswith(distribution.PREFIX):
        return distribution.candidate(distribution.request(path), live, merged)
    tag = path.stem
    require(path.as_posix() == f".github/approvals/{tag}.json", "Invalid approval path")
    record = load_record(tag)
    require(not (ROOT / path).is_symlink() and not (ROOT / path.parent).is_symlink(), "Invalid approval file")
    decision: Record = json.loads((ROOT / path).read_bytes())
    require(
        decision
        == {
            "publish": tag,
            "record_sha256": file_hash(ROOT / ".github/releases" / path.name),
            "immutable_releases_checked": True,
            "tag_immutability_no_bypass_checked": True,
            "parent": commit["parents"][0]["sha"],
        },
        "Approval does not match reviewed record and parent",
    )
    source = record["source"]
    require(api(f"compare/{source}...{sha}")["status"] == "ahead", "Unrelated source")
    evidence(record)
    return record


def evidence(record: Record) -> None:
    """Verify the release approval and its supporting CI evidence."""
    source = record["source"]
    ci = api(f"actions/runs/{record['ci_run']}")
    stage = api(f"actions/runs/{record['staging_run']}")
    check_run(ci, source, "contract.yml", "push")
    check_run(stage, source, record["staging_workflow"], "workflow_run")
    require(
        ci["run_attempt"] == record["ci_attempt"] and stage["run_attempt"] == record["staging_attempt"],
        "Source or staging attempt changed",
    )
    job = api(f"actions/jobs/{record['staging_job']}")
    require(
        job["run_id"] == record["staging_run"]
        and job["head_sha"] == source
        and job["conclusion"] == "success"
        and job["run_attempt"] == record["staging_attempt"]
        and [step["conclusion"] for step in job["steps"] if step["name"] == record["staging_step"]] == ["success"],
        "Missing successful asset verification",
    )


def guards() -> None:
    """Check repository and workflow conditions required for publication."""
    rule = api("rulesets/28281884")
    names = rule["conditions"]["ref_name"]
    require(
        rule["target"] == "tag"
        and rule["enforcement"] == "active"
        and "refs/tags/v*" in names["include"]
        and not names["exclude"]
        and not rule.get("bypass_actors")
        and {"update", "deletion", "non_fast_forward"} <= {item["type"] for item in rule["rules"]},
        "Missing version tag immutability",
    )
    branch = api("rulesets/28281882")
    require(
        branch["target"] == "branch"
        and branch["enforcement"] == "active"
        and "refs/heads/main" in branch["conditions"]["ref_name"]["include"]
        and not branch["conditions"]["ref_name"]["exclude"]
        and {"pull_request", "required_status_checks", "non_fast_forward", "deletion", "required_linear_history"}
        <= {item["type"] for item in branch["rules"]},
        "Main protection changed",
    )


def state(record: Record) -> bool:
    """Return whether the verified release is still a draft."""
    tag = record["tag"]
    pages: list[list[Record]] = json.loads(
        subprocess.check_output(["gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"])
    )
    require(
        [r["id"] for page in pages for r in page if r["tag_name"] == tag] == [record["release_id"]],
        "Missing, duplicate or replaced release",
    )
    release = api(f"releases/{record['release_id']}")
    require(
        release["id"] == record["release_id"]
        and release["tag_name"] == tag
        and release["name"] == record["title"]
        and release["target_commitish"] == record["source"]
        and release["prerelease"] is False
        and hashlib.sha256(release["body"].encode()).hexdigest() == record["notes_sha256"],
        "Release drift",
    )
    actual = sorted((a["name"], a["id"], a["size"], a["digest"], a["state"]) for a in release["assets"])
    expected = sorted((a["name"], a["id"], a["bytes"], "sha256:" + a["sha256"], "uploaded") for a in record["assets"])
    require(actual == expected, "Asset drift")
    refs = [r["object"] for r in api(f"git/matching-refs/tags/{tag}") if r["ref"] == "refs/tags/" + tag]
    if release["draft"] is True:
        require(not refs and not release["published_at"], "Draft tag conflict")
        return True
    require(
        release["draft"] is False
        and release["immutable"] is True
        and bool(release["published_at"])
        and len(refs) == 1
        and refs[0]["type"] == "commit"
        and refs[0]["sha"] == record["source"],
        "Expected immutable release at exact source",
    )
    return False


def download(record: Record, folder: Path, public: bool) -> None:
    """Retrieve and verify the pinned assets using the requested access mode."""
    folder.mkdir()
    tag = record["tag"]
    for item in record["assets"]:
        path = folder / item["name"]
        if public:
            url = f"https://github.com/{REPO}/releases/download/{tag}/{path.name}"
            subprocess.run(
                ["curl", "--fail", "--location", "--proto", "=https", "--retry", "3", "-o", str(path), url], check=True
            )
        else:
            with path.open("xb") as stream:
                subprocess.run(
                    [
                        "gh",
                        "api",
                        "-H",
                        "Accept: application/octet-stream",
                        f"repos/{REPO}/releases/assets/{item['id']}",
                    ],
                    stdout=stream,
                    check=True,
                )
        require(path.stat().st_size == item["bytes"] and file_hash(path) == item["sha256"], "Download mismatch")
        if public:
            subprocess.run(["gh", "release", "verify-asset", tag, str(path), "--repo", REPO], check=True)


def publish(record: Record, sha: str, folder: Path) -> None:
    """Publish the verified draft named by the approval record."""
    guards()
    if state(record):
        require(
            api("rulesets/28281885")["enforcement"] == "disabled",
            "Owner tag creation restriction remains active. Leave the draft unchanged.",
        )
        download(record, folder / "draft", False)
        guards()
        require(state(record), "Concurrent release change")
        current(sha)
        args = ["gh", "api", "--method", "PATCH", f"repos/{REPO}/releases/{record['release_id']}", "-F", "draft=false"]
        if "request" in record:
            args.extend(("-f", "make_latest=true"))
        subprocess.run(args, stdout=subprocess.DEVNULL, check=True)
    verify_public(record, folder)
    if "request" in record:
        for delay in (1, 2, 4, 8, 0):
            if api("releases/latest")["id"] == record["release_id"]:
                return
            if delay:
                time.sleep(delay)
        raise RuntimeError("Published complete distribution is not the latest release")


def verify_public(record: Record, folder: Path) -> None:
    """Verify the published release and its publicly downloadable assets."""
    require(not state(record), "Still a draft")
    subprocess.run(["gh", "release", "verify", record["tag"], "--repo", REPO], check=True)
    download(record, folder / "public", True)
    require(not state(record), "Public state changed")


def main() -> None:
    """Run the release command."""
    if len(sys.argv) == 3 and sys.argv[1] == "audit":
        record = load_record(sys.argv[2])
        evidence(record)
        tag = record["tag"]
        if any(r["ref"] == "refs/tags/" + tag for r in api(f"git/matching-refs/tags/{tag}")):
            with tempfile.TemporaryDirectory() as directory:
                verify_public(record, Path(directory))
            print("Public readback passed", tag)
        else:
            print("Source CI, staging evidence and inventory checked. No public tag. Draft bytes not read.")
        return
    sha = os.environ["GITHUB_SHA"]
    record = select(sha)
    if sys.argv[1:] == ["select"]:
        if record:
            guards()
            with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as out:
                print(f"tag={record['tag']}", file=out)
        return
    require(sys.argv[1:] == ["publish"] and record is not None, "No release selected")
    assert record is not None
    require(record["tag"] == os.environ["APPROVED_TAG"], "Selection changed")
    with tempfile.TemporaryDirectory() as directory:
        if "request" in record:
            from tools.verification import distribution

            distribution.stage(record, Path(directory))
        publish(record, sha, Path(directory))
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
        print(f"Verified https://github.com/{REPO}/releases/tag/{record['tag']}", file=out)
        for run in (
            record["ci_run"],
            record.get("staging_run") or record.get("preview_run"),
            os.environ["GITHUB_RUN_ID"],
        ):
            print(f"- https://github.com/{REPO}/actions/runs/{run}", file=out)
        print("\n```json", json.dumps(record, indent=2), "```", sep="\n", file=out)


if __name__ == "__main__":
    main()
