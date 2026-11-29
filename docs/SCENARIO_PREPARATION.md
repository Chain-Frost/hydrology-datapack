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


## Reproduce the independently compared ARR candidates

The source download and extracted tables were verified in
[one-off hosted run 46246066457](https://github.com/Chain-Frost/pmp-toolkit/actions/runs/46246066457)
against the separately transcribed rendered source pages. The original
publisher PDF is 7,613,021 bytes, SHA-256
`f88aa9cbf5130c3182921f68c33c4817aaed02a465a57949baedf7b6167408e3`.
Retrieve the [original ARR v4.2 PDF](https://www.arr-software.org/pdfs/ARR_190514_Book1_V4.2.pdf)
into authorised local custody. Run the preparation-only PDF command after
installing the existing preparation dependency group:

```text
python -m pip install --group preparation --group dev
python -m tools.preparation.arr_v42 ORIGINAL_PDF NEW_PRIVATE_DIRECTORY
```

The PDF command uses the exact verified edition and page indices, creates
both CSV transcriptions, canonical JSON and a hash receipt only in a new
directory. It refuses any difference from the two independently compared
canonical JSON hashes; no manual retranscription is necessary. All values
are checked against the existing runtime contract. The receipt is candidate
evidence, not a source-rights decision. No original PDF, source payload or
receipt is included in public distribution by the command.

- Rates JSON: `fc0cfe84ae1daad8ecc48d3a2a5e185b8d91ff5473dba5b784a7bda7383c3667`.
- Projections JSON: `eca68615c601c4396a3b7006c33fc14a0d02937b450cc91493a14d11e249c76e`.

The separate runtime source run reproduced published examples 1a–1c
(361, 369 and 355 mm after display rounding). The numerical comparison is
not a substitute for independent scientific and rights approval. No runtime
dependency on PDF reading is introduced.
