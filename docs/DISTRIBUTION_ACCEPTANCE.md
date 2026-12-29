# Reproducible distribution acceptance

The [v1.4.0 acceptance record](CONSOLIDATED_RELEASE.md#published-complete-zip-v140)
covers the complete archive and offline use of the two extracted profiles.

For earlier releases, [Datapack v1.3.0](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0)
delivers the verified 27-resource baseline as `complete` 1.2.0.
[Datapack v1.3.1](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.1)
delivers nine GSAM pre-burst resources separately. See the
[pre-burst acceptance](GSAM_PREBURST_ACCEPTANCE.md) for exact installation and
public verification.

**Historical disposition:** the complete [public.3 release](https://github.com/Chain-Frost/pmp-datapack/releases/tag/v0.1.0-public.3) (20 resources,
seven profiles plus QGIS companion) was independently verified and published;
see [#11 receipt](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7296341904) and [closure](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7297504567). The procedures and
earlier candidate records below are retained for reproducibility and future
*new* reviewed versions, not outstanding gates for public.3. Do not rebuild
or republish unchanged assets or alter existing immutable manifests.

`tools.verification.distribution_acceptance` verifies an explicitly reviewed set
of **new** staging profiles and prepares its release assets. It does not prepare
scientific source data, invent admission decisions, modify an existing immutable
profile, or publish a release. The candidate membership and retained donor
identities are recorded in [the distribution candidate](DISTRIBUTION_CANDIDATE.md).

## Inputs and review pins

Stage the new profiles from the existing validated prepared bytes. Complete their
manifest metadata, applicable original notices and reviewed transformation
records, then generate and bind each new notice index using
[the provenance procedure](PROVENANCE.md#delivered-folder-source-directory).
Every selected profile must use the same new pack version and distribution class.
Each resource ID must occur in only one selected profile. Do not compose a runtime
selection directly from the differently versioned private donor profiles.

The reviewed inventory is a preparation input, separate from the v2
runtime manifest. It pins the complete intended membership, payload schema and
prepared-resource SHA-256, as well as each **new target** manifest SHA-256:

```json
{
  "schema_version": 1,
  "pack_version": "0.1.0-local.dist.1",
  "profiles": {
    "example": {
      "manifest_sha256": "<64 lowercase hexadecimal characters>",
      "resources": {
        "example.resource": {
          "schema": "example.resource-v1",
          "sha256": "<64 lowercase hexadecimal characters>"
        }
      }
    }
  }
}
```

The example is illustrative, not a runnable or admitted profile. Copy the
[candidate inventory](../schemas/distribution-candidate-v1.json) to the private
acceptance workspace and fill its unresolved fields from reviewed target
manifests and retained donor receipts. `null`, missing, duplicate or extra fields
are rejected. Do not replace an established expected payload hash merely because
the staged bytes fail verification. Missing temporal identities must be recovered
from the retained WPI.2 profile, without repeating temporal normalization.

Supply a current compatible Toolkit wheel, its declared source commit, and local
binary dependency wheels for the interpreter/platform used. The supplied wheel
filename must identify `pmp-toolkit`, and the observed installed Toolkit version
must match that wheel version. The legacy manifest `toolkit_versions` list
records prior testing, not a software version restriction. The installed runtime
must actually accept the envelope and required payload schemas; exact resource
identities and observed wheel version are checked. The receipt records the wheel's observed
SHA-256 and supplied build commit as evidence for that run. It does not introduce
a historic-wheel hash restriction. A source commit label cannot be independently
inferred from arbitrary wheel bytes, so it remains explicitly declared build
evidence.

Use a reviewed Toolkit integration build containing any required pending runtime
changes for method-specific acceptance. The installation/inventory check here
does not replace GSDM spatial, applicability or other scientific acceptance.

## Platform selection

For an exact candidate containing only platform-independent data, one clean
offline installation on a supported Python and operating system is sufficient.
For example, a JSON supplement with ordinary portable member names and the
existing ZIP, index and installer contracts can use Linux CPython 3.12.
Record the tested interpreter, host, wheel, pinned input inventory and asset
hashes. Verify the actual payloads, notices, reproducible builds, installed
inventory, method behaviour and refusals. A synthetic run alone is insufficient.

Retain Windows CPython 3.11 acceptance for software changes and candidates
that depend on platform behaviour, including changes to path handling,
extraction, native GIS drivers or binary dependencies. Target additional
platforms when their behaviour is material. Investigate any observed
cross-platform difference before acceptance. The Windows PR and main CI
checks remain required. Scientific review, rights decisions, immutable asset
verification and release approvals are separate requirements.

## Run

From the Datapack repository, using the desired Python interpreter:

```text
python -m tools.verification.distribution_acceptance --inventory COMPLETED_INVENTORY.json --toolkit-wheel CURRENT_TOOLKIT.whl --toolkit-commit FULL_TOOLKIT_SHA --datapack-commit FULL_DATAPACK_SHA --wheelhouse LOCAL_WHEELHOUSE --output NEW_ACCEPTANCE_DIRECTORY STAGED_GSDM STAGED_GTSMR STAGED_SPATIAL STAGED_VECTORS STAGED_CLIMATE_RATE STAGED_CLIMATE_PROJECTION STAGED_GSDM_SEASONAL
```

Replace all uppercase paths and full commit labels with actual reviewed values.
Choose the platform using the criteria above. Use separate new output directories for any targeted additional interpreter checks, supplying compatible
local wheels. Input paths may be outside the repository. Keep all private staged
resources and outputs outside Git history. The output directory must not already
exist and must be outside every input staging profile.

The command performs the following checks:

1. Validate the inventory and manifest v2 contracts. Match every selected
   profile, target manifest, resource ID, payload schema and prepared digest.
2. Require generated original-source and transformation indexes for every selected
   new profile, including `authorised-local` candidates. Verify bound notices and
   evidence. This does not retrofit old immutable private/synthetic archives.
3. Build each profile twice without rewriting its manifest or any resource. Require
   identical archive and detached-index byte counts and SHA-256 values. The existing
   pack builder checks every file against its manifest and enforces the size limit.
4. Create a fresh virtual environment. Install the exact supplied Toolkit wheel and
   its dependencies from the local wheelhouse using `--no-index` and binary wheels.
   The wheelhouse must contain all required compatible dependency wheels; a missing
   dependency fails the run rather than using an online index.
5. Invoke the installed Toolkit in isolated mode with socket operations refused.
   Exercise actual `install_pack`, repeat installation, `Registry.verify`, source
   notices, JSON lookups and `RegistrySet` resource resolution. Verify the actual
   complete resource inventory, schemas and prepared hashes against the review pins.
6. Write the receipt and assets to the new output directory only after all checks
   succeed. Failed acceptance leaves no completed output directory.

The retained files are:

- `distribution-acceptance.json`: build reproducibility, all profile/manifest/index
  and prepared-resource hashes, actual installed inventory, observed Toolkit wheel
  identity/version, declared build commits, interpreter/platform and limitations.
- `reviewed-inventory.json`: the unchanged review input used for the check.
- `assets/<profile>/hydrology-datapack-<version>-<profile>.zip` and its detached
  `.index.json`: release assets prepared without upload.

The temporary virtual environment, installation and repeated-build copy are removed
after the check. Archive/index hashes are deterministic for identical staged bytes;
the receipt records interpreter/platform details and is evidence for a particular
run. The Python 3.11 and 3.14 receipts therefore need not be byte-identical, while
all profile archives and detached indices must agree.

The env-gated two-profile integration test uses the same wheel inputs as CI:

```text
DATAPACK_TEST_TOOLKIT_WHEEL=CURRENT_TOOLKIT.whl DATAPACK_TEST_TOOLKIT_WHEELHOUSE=LOCAL_WHEELHOUSE python -m pytest tests/test_distribution_acceptance.py
```

On Windows, set those environment variables using the selected shell before
running pytest. The test verifies failure cleanup, complete acceptance, actual
installed inventories and unchanged source/evidence bytes using fictional data.

## Remaining release decisions

The helper proves distribution integrity and installed-runtime access. It does not
verify official source URLs online, reinterpret third-party terms, qualify numerical
methods, adopt engineering results, or grant publication approval. Existing source
verification and scientific dispositions remain attached to each resource. Candidate
assets can remain `authorised-local` until the responsible reviewers complete
admission; do not relabel evidence as public acceptance merely to build an archive.

Keep the QGIS companion separate from the v2 profile file allowlist and reuse its
existing prepared raster/vector paths. Include it in the reviewed release inventory
with its own digest and demonstrated relative links. No original BoM archives,
private fixtures or unnecessary source trace geometry enter the runtime profiles.
The companion, source-specific admission, final method replay, release tag/settings
checks and explicit owner publication approval remain separate release gates.
