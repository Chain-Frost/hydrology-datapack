"""Probe protocol controls. The real offline installation runs separately in distribution acceptance."""

import json
import sysconfig
from pathlib import Path
from unittest.mock import Mock

import pytest

from tools.verification import wheel_probe


def test_network_guard() -> None:
    wheel_probe.reject_network("open", ())
    with pytest.raises(RuntimeError, match="Network"):
        wheel_probe.reject_network("socket.connect", ())


@pytest.mark.parametrize(
    ("defect", "reason"),
    [
        ("no profiles", "Select profiles"),
        ("invalid opt-in", "boolean"),
        ("relative root", "absolute"),
        ("relative index", "absolute"),
        ("relative archive", "absolute"),
        ("location", "installed wheel"),
        ("absent", "location is unavailable"),
        ("changed install", "Identical installation"),
        ("ambiguous", "ambiguous resource"),
        ("wrong registry", "wrong registry"),
        ("blank notice", "notice is blank"),
        ("valid", ""),
    ],
)
def test_probe_contract(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], defect: str, reason: str
) -> None:
    # Exercise protocol errors without installing a permanent audit hook in pytest.
    monkeypatch.setattr(wheel_probe, "sys", Mock(platform="test"))
    toolkit = Mock()
    toolkit.__file__ = str(Path(sysconfig.get_path("purelib")) / "pmp_toolkit" / "__init__.py")
    if defect == "absent":
        toolkit.__file__ = None
    elif defect == "location":
        toolkit.__file__ = str(tmp_path / "unexpected.py")
    installer = Mock()
    installer.install_pack.side_effect = [1, 2 if defect == "changed install" else 1]
    provider = Mock()
    registry = provider.Registry.return_value
    registry.resource_ids.return_value = ("sample", "sample") if defect == "ambiguous" else ("sample",)
    registry.metadata.return_value = {"path": "sample.json", "format": "json", "schema": "test"}
    registry.reference.return_value = Mock(
        resource_id="sample", resource_version="1", resource_schema="test", sha256="a" * 64, source_ids=("study",)
    )
    registry.source.return_value = {"notice": "study.md"}
    registry.notice.return_value = "\ufeff  " if defect == "blank notice" else "Attribution"
    registry.pack = Mock(pack_version="1", profile="core", manifest_sha256="b" * 64)
    if defect != "wrong registry":
        provider.RegistrySet.return_value.resolve.return_value = registry
    modules = {
        "pmp_toolkit": toolkit,
        "pmp_toolkit.data.contract": Mock(),
        "pmp_toolkit.data.installer": installer,
        "pmp_toolkit.data.registry": provider,
    }
    monkeypatch.setattr(wheel_probe, "import_module", modules.__getitem__)
    monkeypatch.setattr(wheel_probe, "distributions", Mock(return_value=[]))
    monkeypatch.setattr(wheel_probe, "version", Mock(return_value="1"))
    profile = {"archive": str(tmp_path / "pack.zip"), "index": str(tmp_path / "index.json"), "index_sha256": "c" * 64}
    if defect in ("relative index", "relative archive"):
        profile[defect.split()[1]] = "relative"
    request = tmp_path / "request.json"
    request.write_text(
        json.dumps(
            {
                "data_root": "relative" if defect == "relative root" else str(tmp_path),
                "profiles": [] if defect == "no profiles" else [profile],
                "allow_synthetic": 1 if defect == "invalid opt-in" else False,
            }
        ),
        encoding="utf-8",
    )
    if reason:
        with pytest.raises(RuntimeError, match=reason):
            wheel_probe.main(request)
    else:
        wheel_probe.main(request)
        result = json.loads(capsys.readouterr().out)
        assert result["profiles"][0]["resources"][0]["json_verified"] is True
        assert provider.RegistrySet.return_value.resolve.call_count == 2
