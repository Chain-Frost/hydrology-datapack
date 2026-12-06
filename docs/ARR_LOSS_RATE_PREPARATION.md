# ARR regional climate loss-rate preparation and admission

Refs [Datapack #17](https://github.com/Chain-Frost/hydrology-datapack/issues/17),
[PR #18](https://github.com/Chain-Frost/hydrology-datapack/pull/18) and
[Ryan Tools #370](https://github.com/Chain-Frost/ryan-tools/pull/370).

## Canonical contract

| Field | Identity |
| --- | --- |
| Profile | `climate-loss-rates` (independently selectable) |
| Resource | `arr.climate.loss-rates`, resource version `1.0.0` |
| Schema | [`arr.climate.loss-rates-v1`](../schemas/payloads/arr.climate.loss-rates-v1.json) |
| Format / path | JSON / `resources/loss-rates.json` |
| Source | ARR Book 1 v4.2, Chapter 6, Table 1.6.3, printed pp. 168–169 |
| Units / baseline | % per degC global warming / 1961–1990 |
| Candidate payload | 1,960 bytes; SHA-256 `2dd24b2bd3ddc27e079c5baee421aa0e59fd13876f6749a67dccb675e5dd682d` |

Exactly seven ordered rows with twelve unique named regions, separate
`il` and `cl` objects with numeric `lower`, `central`, `upper` fields,
and a `reference_period` object. JSON Schema checks shape and group
identity; the producer also checks finite values, source precision and
ordered bounds. Consumers must preserve these checks, explicitly select
a declared region and refuse unknown or ambiguous provider mappings.
No generic NRM geography, new GIS layer or provider assignment follows.
Provider geometry, Data Hub factor versions, WA IFD and automatic spatial
selection are separate under #17 / Ryan Tools #369. PR #19 supplies the
shared v2 envelope; this increment adds no competing transport or dependency.

Reuse admitted `arr.climate.rainfall-rates` and `arr.climate.global-warming`
from the [public.3 receipt](https://github.com/Chain-Frost/hydrology-datapack/issues/11#issuecomment-7296341904),
prepared hashes respectively
`fc0cfe84ae1daad8ecc48d3a2a5e185b8d91ff5473dba5b784a7bda7383c3667` and
`eca68615c601c4396a3b7006c33fc14a0d02937b450cc91493a14d11e249c76e`.
No duplicate WA coefficient, projection or derived factor resources.
RegistrySet is same-pack-version; the coordinator must arrange compatible
profiles using unchanged donor payloads or pass explicit verified inputs
through the existing consumer interface. Do not bypass version checks or
modify public.3. Use ARR Eq. 1.6.1 with signed coefficients and the warming
increment relative to the loss baseline, not a pre-industrial temperature
without a documented offset. Do not equate the simple-scaling handoff
tables with provider factors. Pin any derived factors to coefficients,
warming input, baseline and derivation version. See the
[verification record](ARR_LOSS_RATE_VERIFICATION.md). PyRORB and Ryan Tools
maintainers own consumer decoding, mapping and adoption; coordinate
changes via PMP6-A rather than creating a second calculation engine.

## Item-specific source disposition

The [publisher PDF](https://www.arr-software.org/pdfs/ARR_190514_Book1_V4.2.pdf)
copyright page (PDF page 2) declares CC BY 4.0 except separately marked
material, attribution © Commonwealth of Australia (Geoscience Australia)
2019. Table 1.6.3 has no separate restrictive licence marking and credits
CSIRO/Bureau of Meteorology 2015 clusters and adaptation from
[Ho et al. (2023)](https://doi.org/10.1016/j.jhydrol.2023.129950).
The article is not shown as open access on its publisher page.
The general ARR licence and required attribution support public admission
of the published ARR guideline numerical facts and labels in JSON, not
reproduction of the article, figures, map artwork, original PDF or provider
datasets, or a licence claim over those sources. Recommend public admission
for this narrowly defined table after independent confirmation of the
item-specific assessment and exact delivered notice. Author-side staging
remains authorised-local. No release authorisation is inferred.

The staging command extracts original copyright and third-party terms
(PDF page 2) and publisher status/limitations (PDF page 5), links the
original and licence and credits the research source. The generated root
notice index binds the actual source notice and transformation record.
No original PDF, source CSV or prepared profile is uploaded by the command.

The [item-specific source assessment and exact-notice audit](ARR_LOSS_RATE_ADMISSION.md) record further CC BY 4.0 corroboration of all 42 coefficients and supply the actual notice/manifest review material. Preserve the historical donor in authorised custody; independent item-specific admission has passed; package acceptance and release authorisation remain separate.

## Executed candidate acceptance

The [6 December source-bound replay receipt](evidence/arr-loss-rates-receipt.json)
records the exact prepared JSON, notices, transformation record, manifest,
ZIP, index and installed Toolkit wheel identities. Both preparations and
archive rebuilds matched byte-for-byte; all 42 coefficients, 12 names and
three negative endpoints were verified. The published dev3 wheel passed
isolated offline installation and registry lookup of the actual profile.
Windows Python 3.11 quality checks also passed after the lint-only correction.
The hosted runner was ephemeral; no prepared payload or original source
was published. Reproduce with the recorded pypdf version in authorised
custody. Independent admission and release authorisation remain separate.

## Reproduce and stage

Use the held pinned PDF and commit-pinned CSV, not a new transcription.
Run in a new owner-controlled output directory:

```text
python -m pip install --group preparation --group dev
python -m tools.preparation.arr_loss_rates ORIGINAL_PDF REVIEWED_CSV NEW_STAGED_PROFILE 0.1.0.dev3
```

The wrapper calls the existing producer, verifies both original and CSV
hashes and the independently reconstructed JSON pin, validates the payload
schema and assembles the local profile
`0.1.0-local.loss.3/climate-loss-rates` with the v2 envelope and freshly
generated root notice. Use a compatible v2 Toolkit development wheel;
the published dev3 wheel is historical and refuses v2. The prior local.1
and local.2 donors, their receipts and their hashes remain unchanged.
The supplied Toolkit version is a candidate test target, not an assertion
of completed verification. For the already accepted source data, use the
retained donor and public staging inputs instead of repeating conversion.
Replay into a second new directory; compare all bytes. Independently review
the exact manifest and inventory pins and use existing
[distribution acceptance](DISTRIBUTION_ACCEPTANCE.md) with the exact
compatible Toolkit wheel and offline dependency wheelhouse to reproduce
assets and read the JSON through the installed registry.
Generic JSON lookup does not constitute a new typed consumer or site
approval. Following independent admission, stage a new public pack version
with the reviewed rights decision, regenerate/rebind the source directory
and sign the inventory. Never edit the sealed local profile or publish
automatically. PMP6-A owns protected integration; owner separately
authorises release.

## Distribution

Use the canonical [Hydrology Datapack transport](https://github.com/Chain-Frost/hydrology-datapack/issues/20)
for new packages. The retained loss-rate JSON, resource ID, schema ID and
publisher attribution carry forward from the verified donor. The historical prepared profile remains in authorised local custody unchanged. Independent item-specific admission has passed; use the [prepared public staging inputs](ARR_LOSS_RATE_ADMISSION.md#prepared-v2-public-staging-inputs) for the separately reviewed v2 package. Release approval remains outstanding.
