# ARR regional loss-rate candidate verification

## Transformation: arr.climate.loss-rates

- Preparation steps: Convert the pinned reviewed CSV with the existing scenario_tables loss-rates producer after verifying the original PDF and CSV SHA-256.
- Value treatment: unchanged
- Values and precision: Preserve all 42 published decimal coefficients at their source precision; no clipping, interpolation, rounding or factor derivation.
- Structure and metadata: Convert seven ordered source rows to JSON with explicit reference period, region arrays, and separate IL and CL lower/central/upper objects.
- Preserved: All 12 source region names, row order, 1961–1990 reference period, signed endpoints, and distinction between initial and continuing loss.

## Source and acceptance evidence

ARR Book 1 v4.2, Chapter 6, Table 1.6.3, printed pages 168–169
(PDF pages 184–185 one-based). Original PDF: 7,613,021 bytes, SHA-256
`f88aa9cbf5130c3182921f68c33c4817aaed02a465a57949baedf7b6167408e3`.
[Reviewed Ryan Tools CSV](https://github.com/Chain-Frost/ryan-tools/blob/29e526f6e133885ebead8ced5420b65ff167ac6a/docs/work/evidence/wa-ifd/arr_guideline_loss_rates.csv):
712 bytes, SHA-256
`cc4dcc270f9cba287d6e4a5af52058fa048238a73c8ca8cb153cebabfada2825`.
The earlier independent source-cell comparison is recorded in
[Datapack PR #18](https://github.com/Chain-Frost/pmp-datapack/pull/18).
On 6 December the pinned CSV bytes were recovered, all seven groups and
42 values compared to the publisher's rendered table, and the canonical
JSON serialization independently reconstructed: 1,960 bytes, SHA-256
`2dd24b2bd3ddc27e079c5baee421aa0e59fd13876f6749a67dccb675e5dd682d`.
Original PDF byte verification and production producer replay must pass
before a staged candidate exists. The independent source comparison is not
itself a new exact-profile admission review.

Rates are percent per degree of global temperature change. IL and CL
are distinct; the three negative lower endpoints remain negative, not
negative adopted losses. The likely interval is approximately 66%, not
the warming projection interval or a joint distribution of IL and CL.
Section 6.4.4 applies Equation 1.6.1 to storm losses relative to 1961–1990
unless an alternative baseline is justified. The factor is
`(1 + rate / 100) ** delta_temperature_c`; not linear scaling,
not a provider-specific Data Hub factor. Initial loss remains in mm and
continuing loss in mm/h after adjustment. Site loss adoption remains a
separate engineering decision.

## Arithmetic control and retained discrepancy

Author-side independent arithmetic using published Example 2 (Table 1.6.4,
printed p. 173): baseline rainfall 125 mm, IL 15 mm, CL 2.5 mm/h;
warming 1.7, 3.3, 4.1 degC and the stated source rates. Results use the
equation without intermediate rounding. Compare at the published display
precision (rainfall 1 mm, losses 0.1 mm or mm/h).

| Warming (degC) | Rainfall (mm) | IL (mm) | CL (mm/h) |
| ---: | ---: | ---: | ---: |
| 1.7 | 142.4722875173 | 16.0080226420 | 2.8719082657 |
| 3.3 | 161.1418725709 | 17.0185504333 | 3.2723379176 |
| 4.1 | 171.3749773919 | 17.5474900183 | 3.4930269406 |

Eight of nine display values match Table 1.6.4. For the last IL case,
the source prints 17.6 mm; direct equation output rounds to 17.5 mm,
a residual of -0.0525099817 mm relative to the printed value.
The source coefficient and equation are unchanged; no inferred rounding
rule. At 2 degC, the three negative lower rates produce multipliers
0.990025, 0.992016 and 0.998001. At zero warming all multipliers are one.
These are verification calculations only, not a second production engine.

## Scientific and admission boundary

National guideline groups are not provider-native geographic identifiers.
No generic NRM polygon assignment, combined-region mapping, provider factors,
coverage claim, or site selection is authorised by this table. Existing
rainfall-rate and warming resources retain their independent version and
source hashes. Public.3 is unchanged. Authorised-local staging uses the
previous independently compared source cells; the actual notice, manifest,
resource and installed readback require independent candidate review and
separately authorised public distribution.

## Independent admission disposition — 6 December 2026

The preceding historical record is retained unchanged as the original comparison evidence; its earlier pending-admission statements are superseded by [PMP6-A's independent disposition](https://github.com/Chain-Frost/hydrology-datapack/pull/18#issuecomment-7450309074). The independent reviewer reconstructed all 42 numerical coefficients, seven groups and 12 names directly from rendered ARR Table 1.6.3 and obtained the exact 1,960-byte JSON SHA-256 `2dd24b2bd3ddc27e079c5baee421aa0e59fd13876f6749a67dccb675e5dd682d`. The reviewer also inspected the exact delivered original notice and manifest and verified their hashes and the original transformation record. [Targeted audit](https://github.com/Chain-Frost/hydrology-datapack/actions/runs/47600043461) reproduced the historical donor pins and matched all 42 values from the open-access CC BY 4.0 Wasko et al. (2024) Table 2 (https://doi.org/10.5194/hess-28-1251-2024); ARR remains authoritative for group labels, order and the 1961–1990 baseline. The bounded source-rights and scientific payload admission passed. The historical donor remains unchanged; the new profile's licence notice adds the Wasko attribution and records admission. The Example 2 display rounding discrepancy remains as recorded above. No geographic assignment, provider factors, site loss selection, original source article or release authorisation is admitted. The new v2 package requires separate exact-byte manifest/index/notice and installed-resource acceptance.
