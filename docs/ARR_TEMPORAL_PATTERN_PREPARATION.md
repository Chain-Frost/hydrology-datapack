# ARR temporal pattern preparation — #17

The 30 source URLs (15 observed standard/combined region codes, two families)
were extracted from the owner's saved ARR Data Hub 2026v1 HTML results
(including web4.zip). This is a bounded source inventory, not a claim that
every combined region is now known. Reuse the existing regional polygon
qualification in [Ryan Tools #370](https://github.com/Chain-Frost/ryan-tools/pull/370)
and [Datapack #17](https://github.com/Chain-Frost/pmp-datapack/issues/17).
No network acquisition during calculations or routine CI.

On the authorised custody PC, Python 3.11 or the existing normal supported
Python installation:

```text
python -m pip install --group preparation
python -m tools.preparation.arr_patterns PATH_TO_ORIGINALS NEW_OUTPUT
python -m tools.preparation.arr_patterns PATH_TO_ORIGINALS NEW_OUTPUT --download --request-interval-seconds APPROVED_SECONDS
```

The first command prepares a complete local cache without network access.
The download command requires a provider-permitted minimum interval, in seconds,
between the end of one download and the beginning of the next. The hosted
attempt at two seconds hit HTTP 429 after 15 archives and that interval is
rejected. A longer setting does not imply provider approval. Any HTTP or
network error ends the run. Record any Retry-After response, observe the
provider's limits and resolve access before resuming. The two Rwest archives
are the initial parser and Parquet pilot.

Keep the original ZIPs in a durable cache outside the checkout. The converter
validates archive contents before admitting any newly downloaded ZIP to that
cache. It preserves existing files and checks an accompanying
`<archive>.intake.json` when available. A custody receipt must name the archive
and hold its exact SHA-256. Additional provenance fields, including retrieval
URL, time and prior direct-source hash comparisons, carry through to the
combined receipt. When acquiring via a separate custodian, retain the actual
retrieval source and distinguish it from the publisher's reference URL.

The output candidate comprises point and areal pattern Parquet tables with one
row per original event, a variable-length float64 increment array, source
archive/member/row, original region and event ID, duration and time step in
minutes, point frequency category or areal area in km². AllStats metadata are
separate companion Parquet tables preserving original column names and values
as strings with source identifiers. Do not assume EventID is globally unique
or invent a join rule. Source sum deviations are recorded without normalisation.
Combined-region ZIPs may contain multiple Increments and AllStats pairs.
Each component keeps its original member and row identity. An unmatched CSV
member or incompatible schema fails validation. Every written Arrow table
is reopened and compared exactly; no source values are changed deliberately.

The ARR Data Hub [about page](https://data.arr-software.org/about) describes
the CC BY 4.0 source basis and supported ZIP downloads. See the
[ARR temporal pattern source notice](ARR_TEMPORAL_PATTERN_SOURCE_NOTICE.md).
Retain any archive notices and third-party conditions. Independently check full
source-to-Parquet parity and the existing consumer's grouping/selection
semantics, and record resource-specific rights and verification before any
public admission. The additive Parquet format extension in this PR permits
the existing v1 envelope to carry nonspatial Parquet files; the companion
[Toolkit #80](https://github.com/Chain-Frost/pmp-toolkit/pull/80) must be
reviewed and accepted for installer compatibility. The actual four source-bound
candidate files still require resource/schema pins and consumer acceptance.
No release or public data artifacts belong to this preparation PR.
The branch-scoped hosted acquisition workflow has been removed. The normal
contract CI runs against synthetic fixtures.

## Verified local preparation

The complete cache contains 30 archives totalling 2,038,654 bytes.
Fifteen match the published archive and member hashes from the hosted run.
The other fifteen were retrieved from their published ARR Data Hub URLs in
one serial local run with an explicit ten-second minimum pause and no retry
or rate-limit response. This is the observed result for this batch.

| Parquet file | Rows |
| --- | ---: |
| `point_patterns.parquet` | 12,960 |
| `point_allstats.parquet` | 13,523 |
| `areal_patterns.parquet` | 16,038 |
| `areal_allstats.parquet` | 16,038 |

An independent CSV-to-Parquet comparison verified all 748,008 increment
values at source decimal precision, all AllStats field values, and every
archive, member and source row. All 563 additional point AllStats rows were
retained. An offline replay with the same Python and PyArrow versions
produced byte-identical Parquet files. The candidate folder carries a local
source notice, an original-source inventory and a checksum list.

[Preparation receipt](evidence/arr-temporal-patterns-receipt.json) ?
[Verification and output hashes](evidence/arr-temporal-patterns-verification.json)
