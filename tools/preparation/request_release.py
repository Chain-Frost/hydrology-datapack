"""Open the one-file owner PR for an approved public profile artifact."""

import argparse
import base64
import json
import subprocess

from tools.verification import distribution as dist
from tools.verification import release as pub


def send(endpoint: str, method: str, **fields: object) -> pub.Record:
    """Send a release-request API call and decode the returned record."""
    result: pub.Record = json.loads(
        subprocess.check_output(
            ["gh", "api", "--method", method, f"repos/{pub.REPO}/{endpoint}", "--input", "-"],
            input=json.dumps(fields).encode(),
        )
    )
    return result


def main() -> None:
    """Run the request release command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("artifact_id", type=int)
    parser.add_argument("evidence")
    parser.add_argument("summary")
    args = parser.parse_args()
    user = json.loads(subprocess.check_output(["gh", "api", "user"]))
    pub.require(user["id"] == pub.OWNER, "Use the repository owner account")
    pub.guards()
    pub.require(pub.api("immutable-releases")["enabled"], "Immutable releases must be enabled")
    pub.require(pub.api("rulesets/28281885")["enforcement"] == "disabled", "Creation restriction active")
    artifact = pub.api(f"actions/artifacts/{args.artifact_id}")
    pub.require(not artifact["expired"], "Expired source")
    data: pub.Record = dict(
        publish=args.tag,
        artifact_id=args.artifact_id,
        sha256=artifact["digest"].removeprefix("sha256:"),
        evidence=args.evidence,
        summary=args.summary,
    )
    dist.validate(data, args.tag)
    path = dist.PREFIX + args.tag + ".json"
    base = pub.api("git/ref/heads/main")["object"]["sha"]
    branch = f"release/{args.tag}"
    title = f"Publish Hydrology Datapack {args.tag}"
    send("git/refs", "POST", ref="refs/heads/" + branch, sha=base)
    content = base64.b64encode((json.dumps(data, indent=2) + "\n").encode()).decode()
    send("contents/" + path, "PUT", branch=branch, message=title, content=content)
    pr = send(
        "pulls",
        "POST",
        head=branch,
        base="main",
        title=title,
        body=f"""{args.summary}

[Review evidence]({args.evidence}) · Source artifact {args.artifact_id} · SHA-256 `{data["sha256"]}`

Review the inventory and download instructions in the Windows CI summary.
Owner squash merge authorises automatic publication of these exact files.""",
    )
    print(pr["html_url"])


if __name__ == "__main__":
    main()
