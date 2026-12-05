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
python -m tools.preparation.arr_patterns PATH_TO_ORIGINALS NEW_OUTPUT --download
```

The explicit download option requests each missing published static ZIP once,
serially, with the two Rwest archives as the initial parser/Parquet pilot.
Network errors terminate the campaign, including 403/429; do not retry through
different identities or bypass provider controls. Without the flag the command
only reads local source archives. Existing archives are treated as local input
and inventoried, not replaced. Verify the exact original source hashes before
acceptance or resuming from a different machine. Preserve original ZIPs in
authorised custody; a generated receipt records archive and member digests.

The output candidate comprises point and areal pattern Parquet tables with one
row per original event, a variable-length float64 increment array, source
archive/member/row, original region and event ID, duration and time step in
minutes, point frequency category or areal area in km². AllStats metadata are
separate companion Parquet tables preserving original column names and values
as strings with source identifiers. Do not assume EventID is globally unique
or invent a join rule. Source sum deviations are recorded without normalisation.
Any unknown CSV or incompatible schema fails closed. Every written Arrow table
is reopened and compared exactly; no source values are changed deliberately.

The ARR Data Hub [about page](https://data.arr-software.org/about) describes
the CC BY 4.0 source basis and supported ZIP downloads. Retain the actual
archive notices and any third-party conditions, independently check full
source-to-Parquet parity and the existing consumer's grouping/selection
semantics, and record resource-specific rights and verification before any
public admission. Current manifest v1 does not admit Parquet; a subsequent
reviewed envelope/consumer extension is required, not part of this candidate
conversion. No release, no public data artifacts, no changes to installed
PMP profiles or Ryan Tools. The temporary branch-scoped hosted acquisition
workflow is an alternative to the cloud session's DNS failure, not a permanent
provider dependency in CI; remove it before integration.
