"""Exercise fictional data lookup using a clean installed Toolkit wheel and the standard library."""

import hashlib
import json
import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path


def reject_network(event: str, _: tuple[object, ...]) -> None:
    if event.startswith("socket."):
        raise RuntimeError("Network use is incompatible with offline pack access")


def main(directory: Path) -> None:
    sys.addaudithook(reject_network)
    import pmp_toolkit  # type: ignore[import-not-found]

    if pmp_toolkit.__file__ is None:
        raise RuntimeError("Toolkit package location is unavailable")
    location = Path(pmp_toolkit.__file__).resolve()
    if not location.is_relative_to(Path(sysconfig.get_path("purelib")).resolve()):
        raise RuntimeError("Toolkit must be imported from the installed wheel")
    manifest = json.loads((directory / "manifest.json").read_bytes())
    if version("pmp-toolkit") not in manifest["toolkit_versions"]:
        raise RuntimeError("Installed Toolkit wheel is incompatible")
    resource = next(item for item in manifest["resources"] if item["id"] == "synthetic.signal")
    payload = (directory / resource["path"]).read_bytes()
    if hashlib.sha256(payload).hexdigest() != manifest["files"][resource["path"]]["sha256"]:
        raise RuntimeError("Prepared resource checksum mismatch")
    source = manifest["sources"][resource["source_ids"][0]]
    notice = (directory / source["notice"]).read_text(encoding="utf-8")
    evidence = (directory / resource["verification"]["evidence"]).read_text(encoding="utf-8")
    if "No Bureau of Meteorology source was used" not in notice or "Synthetic validation" not in evidence:
        raise RuntimeError("Installed notice or verification record is missing")
    print(json.dumps({"pack_version": manifest["pack_version"], "resource": json.loads(payload)}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
