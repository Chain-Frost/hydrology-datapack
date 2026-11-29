# WP13 scenario-table preparation

This is a development-only producer for the three contracts from
[Toolkit PR #47](https://github.com/Chain-Frost/pmp-toolkit/pull/47).
It does not acquire source data, infer rights, digitise charts, calculate PMP
or admit a pack. No publisher values are in the tool or its tests.

Use a UTF-8 CSV containing the already reviewed exact source values with
the following headers, and preserve that CSV privately with its original
source, precision evidence and independent cell comparison.

| Kind | CSV header | Toolkit resource / schema / units |
| --- | --- | --- |
| rates | duration_s,lower,central,upper | arr.climate.rainfall-rates / arr.climate.rainfall-rates-v1 / %/degC |
| projections | ssp,start_year,end_year,lower_c,central_c,upper_c | arr.climate.global-warming / arr.climate.global-warming-v1 / degC |
| monthly | month,moisture_percent | gsdm.monthly-moisture / gsdm.monthly-moisture-v1 / % |

Rates require ten exact ordered duration classes, including the one-hour
and 24-hour bands. Projection rows require the four SSPs and three horizon
periods from ARR Table 1.6.2. Output order is pathway then horizon; reference
period is 1961–1990. Monthly rows require April through November, ordered.
Numeric tokens must be finite nonnegative decimals whose shortest binary64
round-trip decimal equals the source value. Bounds must remain ordered;
no invented cells, rounding or interpolation. The existing private Figure 7
digitisation should be reused, not repeated.

For each table run:

```text
python -m tools.preparation.scenario_tables KIND ORIGINAL ORIGINAL_SHA256 REVIEWED_CSV CSV_SHA256 OUTPUT_JSON
```

The command checks both exact input byte hashes, refuses existing output
paths, writes deterministic Toolkit-compatible JSON, and prints its digest.
It never changes source bytes. A matched hash is not an independent comparison
of the transcription with the original. Keep both input identities,
source-cell locators, original precision, notice, rights and independent
review alongside the prepared output. The existing build_pack and v1
manifest machinery remains unchanged.

Propose separate climate-rate, climate-projection and GSDM-seasonal profiles
to keep independent source rights dispositions and admission distinct.
Agree immutable profile membership/version with #6 and #24 before assembly.
Do not add these resources to an already-pinned pack version or alter the
existing initial-profile preflight catalogue; use the existing general v1
pack builder and Toolkit decoder for new proposed profiles. Do not publish
source payloads or claim scientific approval based on structural checks.

Primary source: ARR Book 1 v4.2 Tables 1.6.1, 1.6.5 and 1.6.2, printed
pp. 165, 174 and 166; CC BY 4.0 except marked material, attribution
© Commonwealth of Australia (Geoscience Australia) 2019. Table 1.6.2 adapts
IPCC AR6 and has separate source rights review. GSDM June 2003 Figure 7
remains under the existing BoM-specific rights disposition. Do not put
private BoM data or unresolved-rights projections in public Git.
