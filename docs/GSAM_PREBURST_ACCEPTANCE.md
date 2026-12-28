# GSAM pre-burst supplement 1.3.1 verification

[Datapack v1.3.1](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1)
publishes nine historical annual pre-burst series as a separate supplement.
Use the 27-resource `complete` 1.2.0 profile distributed in
[v1.3.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0)
for design bursts and retain its project pins. The [source register](PROVENANCE.md)
records permission for the prepared JSON. The
[publication receipt](https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7966381196)
records independent public download, attestation and installed verification
with the released Toolkit 0.1.3 wheel. The published tag points to
`62735d8920b07217fe22d6a2ae534f64b3f12a80`.

## Accepted installation

**Passed on Linux CPython 3.12.16.** This standalone supplement contains
nine JSON series with textual notices and verification records in the
existing v2 transport. It uses the unchanged Toolkit 0.1.3 installer and
has no platform-specific data dependency. Under the [platform criteria](DISTRIBUTION_ACCEPTANCE.md#platform-selection)
the exact offline replay completes installation acceptance. No additional
workstation run is required.

The [reviewed preparation revision](https://github.com/Chain-Frost/hydrology-datapack/pull/34)
`663b1cb340a9855a41e0153ee7a128aee5cacae4` and merged
`52fde3d6c04f8a7a61bd639815ea5092f93887b7` share tree
`5254918a905c70fb4101e9ed6da3ccc4f1f4591e`. The [acceptance record](https://github.com/Chain-Frost/hydrology-datapack/issues/29#issuecomment-7949938338)
retains the inventory and receipt hashes. Its Windows handoff is superseded.

The clean install verified the [exact assets](GSAM_PREPARATION.md#gsam-pre-burst-supplement-131)
and all nine resources. A separate offline replay paired them with the
unchanged 27-resource baseline. Both spatial choices across nine zone and
duration combinations matched 220 antecedent amounts within 1e-12 mm.
Two positive controls exported. The other 16 refused export without
longer-duration evidence. The [Windows CI run](https://github.com/Chain-Frost/hydrology-datapack/actions/runs/51051524511)
used synthetic data. No exact-file Windows run is claimed.

## Optional reproduction on Windows CPython 3.11

Use a fresh directory containing the [published ZIP and detached index](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1),
the [released Toolkit 0.1.3 wheel](https://github.com/Chain-Frost/pmp-toolkit/releases/download/v0.1.3/pmp_toolkit-0.1.3-py3-none-any.whl)
and a compatible local dependency wheelhouse. The wheelhouse can be prepared
in advance using `py -3.11 -m pip download --only-binary=:all: --dest wheelhouse ./pmp_toolkit-0.1.3-py3-none-any.whl`.
Leave the data archive sealed. Run these PowerShell commands offline.

```powershell
$ErrorActionPreference = "Stop"
$wheel = "pmp_toolkit-0.1.3-py3-none-any.whl"
$archive = "hydrology-datapack-1.3.1-bom-gsam-preburst.zip"
$index = "hydrology-datapack-1.3.1-bom-gsam-preburst.index.json"
$pin = "2198c6f150a07ee496d4f1a5825b1e8ac8225aca1caea9c02272262a90bf9ab6"
$manifest = "d420cd8f44872ca26eb110b5556a15f764b1de83d3db84ac741d6c35f5934415"
if ((Get-FileHash $wheel -Algorithm SHA256).Hash -ne "41e5acd55b7229e03f08b662d8f70ef819549098928e89a4e52dd3d293a2905b") { throw "Wrong wheel" }
if ((Get-FileHash $archive -Algorithm SHA256).Hash -ne "6f23ea8c231bf6fce7c3c29797b706b52053837ee3f1bcac7027ba1312e28ece") { throw "Wrong ZIP" }
if ((Get-FileHash $index -Algorithm SHA256).Hash -ne $pin) { throw "Wrong index" }
if ((Test-Path .venv) -or (Test-Path antecedent)) { throw "Select a fresh directory" }
py -3.11 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "venv failed" }
$python = ".\.venv\Scripts\python.exe"
$cli = ".\.venv\Scripts\pmp-toolkit.exe"
& $python -I -m pip --isolated install --no-index --only-binary=:all: --find-links wheelhouse "./$wheel"
if ($LASTEXITCODE -ne 0) { throw "Wheel installation failed" }
& $python -I -m pip check
if ($LASTEXITCODE -ne 0) { throw "Dependencies failed" }
& $cli data install $archive --data-root antecedent --index $index $pin
if ($LASTEXITCODE -ne 0) { throw "Profile installation failed" }
foreach ($operation in "verify", "sources") {
    $json = & $cli data $operation --data-root antecedent --index $index $pin
    if ($LASTEXITCODE -ne 0) { throw "Profile check failed" }
    $check = ($json -join "`n") | ConvertFrom-Json
    $profile = $check.profiles[0]
    if ($check.status -ne "verified" -or $check.profiles.Count -ne 1 -or
        $profile.pack.manifest_sha256 -ne $manifest -or $profile.distribution -ne "public" -or
        $profile.resources.Count -ne 9) { throw "Unexpected inventory" }
    Write-Output "$operation passed for nine resources"
}
```

For an optional replay, record the Python version, wheel and index hashes,
commands and outcome. Refuse a changed or missing file. Do not regenerate the published assets to
work around a discrepancy.

For an optional application replay with the separate design profile and
`models` extra, follow the [Toolkit example](https://github.com/Chain-Frost/pmp-toolkit/blob/9903f2a31c1edf8cbd4c9c6c5584e4cbff3a74e3/examples/gsam_complete_storm.py).
Use `--preburst antecedent` followed by the index path and its trusted digest.
The hypothetical Coastal 24 h control combines 93.36 mm of antecedent
rainfall and a 600 mm burst over 57 hours. Its limits are test inputs.
The control does not establish site eligibility or supply longer-duration
evidence for other storms.
