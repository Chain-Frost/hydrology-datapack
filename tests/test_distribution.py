"""Exercise deterministic packaging and the offline install contract with invented data."""

import hashlib
import json
import os
import shutil
import stat
import subprocess
import venv
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import cast
from zipfile import ZipFile, ZipInfo

import pytest
from packaging.utils import parse_wheel_filename

from tools.contract import PackError, file_digest, json_bytes, parse_index, parse_manifest, read_json
from tools.preparation.build_pack import build_pack
from tools.verification.demo_pack import DATASET, TOOLKIT_VERSION, stage_synthetic
from tools.verification.reference_install import install, verify_installed

VERSION = "0.1.0-synthetic.1"
NEXT_VERSION = "0.1.0-synthetic.2"
VALUES = {"samples": [0, 1, 2, 3], "signal": [11, 13, 17, 19]}


@pytest.fixture
def release(tmp_path: Path) -> tuple[Path, Path]:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    pack = build_pack(staged, tmp_path / "release")
    shutil.rmtree(staged)
    return pack


def load_index(path: Path):
    return parse_index(path.read_bytes())


def test_deterministic_replay_and_notices(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    staged = tmp_path / "repeat"
    stage_synthetic(staged, VERSION)
    other_zip, other_index = build_pack(staged, tmp_path / "repeat-release")
    assert file_digest(archive) == file_digest(other_zip)
    assert index_path.read_bytes() == other_index.read_bytes()
    shutil.rmtree(staged)

    root = tmp_path / "data"
    installed = install(index_path, archive, root, TOOLKIT_VERSION)
    index = load_index(index_path)
    assert installed == root / VERSION / "core"
    manifest = verify_installed(installed, index, TOOLKIT_VERSION)
    assert manifest["resources"][0]["id"] == DATASET
    assert read_json((installed / "resources/signal.json").read_bytes()) == VALUES
    assert "without warranty" in (installed / "notices/synthetic.md").read_text(encoding="utf-8")
    assert install(index_path, archive, root, TOOLKIT_VERSION) == installed

    stage_synthetic(staged, NEXT_VERSION)
    other_zip, other_index = build_pack(staged, tmp_path / "new-version")
    second = install(other_index, other_zip, root, TOOLKIT_VERSION)
    assert second == root / NEXT_VERSION / "core"
    assert verify_installed(installed, index, TOOLKIT_VERSION)["pack_version"] == VERSION
    assert verify_installed(second, load_index(other_index), TOOLKIT_VERSION)["pack_version"] == NEXT_VERSION


def test_historical_toolkit_version_does_not_gate_install(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    root = tmp_path / "data"
    installed = install(index_path, archive, root, "99.1.1")
    assert installed == root / VERSION / "core"
    manifest = verify_installed(installed, load_index(index_path), "99.1.1")
    assert manifest["toolkit_versions"] == [TOOLKIT_VERSION]
    assert read_json((installed / "resources/signal.json").read_bytes()) == VALUES
    assert install(index_path, archive, root, "99.1.2") == installed
    assert not list(root.rglob(".staging-*"))


def test_wrong_archive_digest_rejected(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    with archive.open("ab") as file:
        file.write(b"untrusted trailing bytes")
    with pytest.raises(PackError, match="pinned size"):
        install(index_path, archive, tmp_path / "data", TOOLKIT_VERSION)
    assert not (tmp_path / "data").exists()


def test_mismatched_profile_pin_rejected(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    other_archive = archive.with_name(archive.name.replace("-core.zip", "-spatial.zip"))
    archive.rename(other_archive)
    index = load_index(index_path)
    index["profile"] = "spatial"
    index["asset"]["name"] = other_archive.name
    index_path.write_bytes(json_bytes(index))
    with pytest.raises(PackError, match="pinned profile"):
        install(index_path, other_archive, tmp_path / "data", TOOLKIT_VERSION)


def test_unsupported_schema_rejected(tmp_path: Path) -> None:
    stage_synthetic(tmp_path, VERSION)
    manifest = (tmp_path / "manifest.json").read_bytes().replace(b'"schema_version": 2', b'"schema_version": 1')
    with pytest.raises(PackError, match="schema_version"):
        parse_manifest(manifest)


def test_manifest_validates_exact_version_and_hash_strings(tmp_path: Path) -> None:
    stage_synthetic(tmp_path, VERSION)
    manifest = json.loads((tmp_path / "manifest.json").read_bytes())
    manifest["toolkit_versions"] = ["1.0.0+downstream.1"]
    assert parse_manifest(json_bytes(manifest))["toolkit_versions"] == ["1.0.0+downstream.1"]
    manifest["toolkit_versions"] = ["1..0"]
    with pytest.raises(PackError, match="Invalid Toolkit version"):
        parse_manifest(json_bytes(manifest))
    manifest["toolkit_versions"] = [TOOLKIT_VERSION]
    manifest["profile"] += "\n"
    with pytest.raises(PackError, match="profile"):
        parse_manifest(json_bytes(manifest))
    manifest["profile"] = "core"
    manifest["sources"]["synthetic.samples"]["sha256"] += "\n"
    with pytest.raises(PackError, match="sha256"):
        parse_manifest(json_bytes(manifest))


def test_profile_named_with_underscore_round_trips(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    manifest = staged / "manifest.json"
    manifest.write_bytes(manifest.read_bytes().replace(b'"profile": "core"', b'"profile": "spatial_east"'))
    archive, index_path = build_pack(staged, tmp_path / "release")
    assert install(index_path, archive, tmp_path / "data", TOOLKIT_VERSION).name == "spatial_east"


def test_bad_profile_rejects_build_before_creating_output(tmp_path: Path) -> None:
    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    manifest = staged / "manifest.json"
    manifest.write_bytes(manifest.read_bytes().replace(b'"profile": "core"', b'"profile": "con"'))
    output = tmp_path / "release"
    with pytest.raises(PackError, match="reserved on Windows"):
        build_pack(staged, output)
    assert not output.exists()


def test_metadata_rejects_decimal_byte_counts(tmp_path: Path, release: tuple[Path, Path]) -> None:
    _, index = release
    envelope = json.loads(index.read_bytes())
    envelope["asset"]["bytes"] = float(envelope["asset"]["bytes"])
    with pytest.raises(PackError, match="Expected a JSON integer for archive byte count"):
        parse_index(json_bytes(envelope))

    staged = tmp_path / "staged"
    stage_synthetic(staged, VERSION)
    body = json.loads((staged / "manifest.json").read_bytes())
    body["files"]["resources/signal.json"]["bytes"] = float(body["files"]["resources/signal.json"]["bytes"])
    with pytest.raises(PackError, match="Expected a JSON integer for byte count"):
        parse_manifest(json_bytes(body))


def test_public_compatibility_and_independent_identities(tmp_path: Path) -> None:
    stage_synthetic(tmp_path, VERSION)
    manifest = json.loads((tmp_path / "manifest.json").read_bytes())
    manifest.update(pack_version="1.0.0", distribution="public")
    resource = manifest["resources"][0]
    resource["conversion"]["method"] = "transcription"
    resource["rights"]["status"] = "public-admitted"
    resource["verification"]["status"] = "independently-verified"

    with pytest.raises(PackError, match="reserved for synthetic"):
        parse_manifest(json_bytes(manifest))
    manifest["toolkit_versions"] = ["1.0.0"]
    for record, field in (("conversion", "operator"), ("verification", "reviewer"), ("rights", "reviewer")):
        original = resource[record][field]
        resource[record][field] = " \t "
        with pytest.raises(PackError, match=field):
            parse_manifest(json_bytes(manifest))
        resource[record][field] = original
    resource["verification"]["reviewer"] = resource["conversion"]["operator"].upper()
    with pytest.raises(PackError, match="Independent verification"):
        parse_manifest(json_bytes(manifest))


def _rewrite_zip(archive: Path, transform: Callable[[ZipInfo, bytes], tuple[ZipInfo, bytes]]) -> None:
    temporary = archive.with_suffix(".rewrite.zip")
    with ZipFile(archive) as original, ZipFile(temporary, "w") as changed:
        for member in original.infolist():
            info, data = transform(member, original.read(member))
            changed.writestr(info, data)
    temporary.replace(archive)


@pytest.mark.parametrize(
    ("fault", "message"),
    [
        ("unexpected_path", "unexpected members"),
        ("symlink", "Unsupported ZIP member"),
        ("member_comment", "Unsupported ZIP member"),
        ("archive_comment", "unsupported layout"),
        ("local_header", "ZIP local header disagrees"),
        ("local_timestamp", "ZIP local header disagrees"),
        ("local_date", "ZIP local header disagrees"),
        ("member_disk", "Unsupported ZIP member"),
        ("altered_payload", "does not match the manifest"),
        ("manifest_hash", "Manifest size or hash is invalid"),
    ],
)
def test_rejects_invalid_members_and_cleans_staging(
    tmp_path: Path,
    release: tuple[Path, Path],
    fault: str,
    message: str,
) -> None:
    archive, index_path = release
    index = load_index(index_path)

    def corrupt(member: ZipInfo, data: bytes) -> tuple[ZipInfo, bytes]:
        if member.filename == "resources/signal.json":
            if fault == "unexpected_path":
                member.filename = "../outside.json"
            elif fault == "symlink":
                member.external_attr = (stat.S_IFLNK | 0o777) << 16
            elif fault == "member_comment":
                member.comment = b"unrecognised metadata"
            elif fault == "altered_payload":
                data = bytes([data[0] ^ 1]) + data[1:]
        return member, data

    _rewrite_zip(archive, corrupt)
    if fault == "archive_comment":
        with ZipFile(archive, "a") as bundle:
            bundle.comment = b"unrecognised metadata"
    local_fields = {
        "local_header": (8, b"\x08\x00"),
        "local_timestamp": (10, b"\x00\x08"),
        "local_date": (12, b"\x22\x00"),
    }
    if fault in local_fields:
        field_offset, field_value = local_fields[fault]
        with ZipFile(archive) as bundle:
            offset = bundle.getinfo("resources/signal.json").header_offset
        with archive.open("r+b") as raw:
            raw.seek(offset + field_offset)
            raw.write(field_value)
    if fault == "member_disk":
        with archive.open("r+b") as raw:
            raw.seek(-6, os.SEEK_END)
            directory_start = int.from_bytes(raw.read(4), "little")
            raw.seek(directory_start + 34)
            raw.write(b"\x01\x00")
    index["asset"] = {"name": archive.name, **file_digest(archive)}
    if fault == "manifest_hash":
        index["manifest_sha256"] = hashlib.sha256(b"another manifest").hexdigest()
    index_path.write_bytes(json_bytes(index))
    root = tmp_path / "data"
    with pytest.raises(PackError, match=message):
        install(index_path, archive, root, TOOLKIT_VERSION)
    assert not (root / VERSION / "core").exists()
    assert not (root / VERSION / "outside.json").exists()
    assert not list(root.rglob(".staging-*"))


def test_installed_mutation_is_detected_and_never_overwritten(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    root = tmp_path / "data"
    installed = install(index_path, archive, root, TOOLKIT_VERSION)
    resource = installed / "resources/signal.json"
    resource.write_bytes(b"{}")
    with pytest.raises(PackError, match="does not match the manifest"):
        install(index_path, archive, root, TOOLKIT_VERSION)
    assert resource.read_bytes() == b"{}"


def test_repacked_archive_cannot_replace_installed_version(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    root = tmp_path / "data"
    installed = install(index_path, archive, root, TOOLKIT_VERSION)
    index = load_index(index_path)
    receipt = (installed / "installed-index.json").read_bytes()

    def change_zip_metadata(member: ZipInfo, data: bytes) -> tuple[ZipInfo, bytes]:
        member.date_time = (2000, 1, 1, 0, 0, 0)
        return member, data

    _rewrite_zip(archive, change_zip_metadata)
    index["asset"] = {"name": archive.name, **file_digest(archive)}
    index_path.write_bytes(json_bytes(index))
    with pytest.raises(PackError, match="bound to a different asset"):
        install(index_path, archive, root, TOOLKIT_VERSION)
    assert (installed / "installed-index.json").read_bytes() == receipt


def test_concurrent_identical_install_deduplicates(tmp_path: Path, release: tuple[Path, Path]) -> None:
    archive, index_path = release
    root = tmp_path / "data"
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(install, index_path, archive, root, TOOLKIT_VERSION)
        second = executor.submit(install, index_path, archive, root, TOOLKIT_VERSION)
        assert first.result() == second.result() == root / VERSION / "core"
    assert not list(root.rglob(".staging-*"))


def test_clean_toolkit_wheel_offline_lookup(tmp_path: Path) -> None:
    wheel_arg = os.environ.get("DATAPACK_TEST_TOOLKIT_WHEEL")
    if wheel_arg is None:
        pytest.skip("Set DATAPACK_TEST_TOOLKIT_WHEEL to a current compatible Toolkit wheel")
    wheelhouse_arg = os.environ.get("DATAPACK_TEST_TOOLKIT_WHEELHOUSE")
    if wheelhouse_arg is None:
        pytest.fail("Set DATAPACK_TEST_TOOLKIT_WHEELHOUSE to the prepared local dependency wheels")
    wheel = Path(wheel_arg).resolve(strict=True)
    wheelhouse = Path(wheelhouse_arg).resolve(strict=True)
    distribution, wheel_version, _, _ = parse_wheel_filename(wheel.name)
    assert distribution == "pmp-toolkit"
    staged = tmp_path / "current-wheel-staged"
    wheel_pack_version = "0.1.0-synthetic.3"
    stage_synthetic(staged, wheel_pack_version)
    manifest_path = staged / "manifest.json"
    manifest = parse_manifest(manifest_path.read_bytes())
    manifest["toolkit_versions"] = [str(wheel_version)]
    manifest_path.write_bytes(json_bytes(manifest))
    archive, index_path = build_pack(staged, tmp_path / "current-wheel-release")
    shutil.rmtree(staged)
    environment = tmp_path / "venv"
    venv.create(environment, with_pip=True)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run(
        [
            python,
            "-I",
            "-m",
            "pip",
            "--isolated",
            "install",
            "--no-index",
            "--only-binary=:all:",
            "--find-links",
            wheelhouse,
            wheel,
        ],
        cwd=tmp_path,
        check=True,
    )
    request = tmp_path / "probe-request.json"
    request.write_bytes(
        json_bytes(
            {
                "data_root": str(tmp_path / "data"),
                "allow_synthetic": True,
                "profiles": [
                    {
                        "archive": str(archive),
                        "index": str(index_path),
                        "index_sha256": file_digest(index_path)["sha256"],
                    }
                ],
            }
        )
    )
    probe = Path(__file__).resolve().parents[1] / "tools" / "verification" / "wheel_probe.py"
    result = cast(dict[str, object], read_json(subprocess.check_output([python, "-I", probe, request], cwd=tmp_path)))
    assert result["toolkit_version"] == str(wheel_version)
    assert result["synthetic_signal"] == VALUES
    assert result["profiles"] == [
        {
            "pack_version": wheel_pack_version,
            "profile": "core",
            "manifest_sha256": load_index(index_path)["manifest_sha256"],
            "resource_ids": [DATASET],
            "resources": [
                {
                    "id": DATASET,
                    "version": "1.0.0",
                    "schema": "synthetic.signal-v1",
                    "path": "resources/signal.json",
                    "sha256": manifest["files"]["resources/signal.json"]["sha256"],
                    "source_ids": ["synthetic.samples"],
                    "json_verified": True,
                }
            ],
        }
    ]


@pytest.mark.parametrize("token", [b"1e999", b"-1e999"])
def test_json_number_overflow(token: bytes) -> None:
    with pytest.raises(PackError, match="finite floating-point range"):
        read_json(b'{"value":' + token + b"}")
    assert read_json(b"1e308") == 1e308
