# ARR Data Hub temporal patterns source notice

**Source dataset** — Australian Rainfall and Runoff (ARR) Data Hub point and
areal temporal patterns, published source layer `2016_v2`. The acquisition
inventory records 16 observed standard and combined region codes, with one
ZIP per family per code (32 archives). The prior 30-archive snapshot and its
receipt are retained unchanged. The additional `WT_ECnorth` archive/member
identities and full output hashes are recorded in the independent custody
receipt linked from ARR_TEMPORAL_PATTERN_PREPARATION.md.

**Copyright and licence** — © Commonwealth of Australia (Geoscience
Australia). The Data Hub identifies the data it accesses as published under
the Creative Commons Attribution 4.0 International licence. The four prepared
tables are attributed and distributed under those source terms when admitted.
The GA ARR website requests the attribution © Commonwealth of Australia
(Geoscience Australia) 2019 for its material and retention of any accompanying
notices. Retain source-specific attribution, complete licence and applicable
disclaimers from the actual donor; the prepared tables are not publisher-issued
originals. The source rights basis was rechecked on 6 December 2026 without
identifying a conflicting condition. See the [publisher's data and attribution statement](https://data.arr-software.org/about),
the [Geoscience Australia ARR copyright statement](https://arr.ga.gov.au/copyright)
and the [CC BY 4.0 licence and disclaimer of warranties](https://creativecommons.org/licenses/by/4.0/legalcode.en).

**Prepared representation** — PMP Datapack combined the ZIP members into four
Zstandard-compressed Parquet tables. The two pattern tables store the original
percentage increments as float64 arrays, with duration and time step in
minutes. The point table retains AEP category and the areal table retains area
in square kilometres. The two AllStats tables contain the original metadata
values as text, including records without an increment counterpart. All four
tables retain archive code, original member and source row. Combined archives
retain their component CSVs as distinct sources. The preparation retains
published increment values without resampling, normalization or unit conversion.

**Applicability** — The prepared representation covers the received archive
inventory. Geographic region assignment and the catalogue of all possible
combined regions are separate qualifications. See the
[Data Hub limitations](https://data.arr-software.org/limitations).

**Original source identities** — The [32-archive receipt-derived inventory](evidence/arr-temporal-patterns-donor-inventory.json)
records all exact original unmodified archive links, archive and member
SHA-256 hashes, and prepared table pins. The [installed donor readback](https://github.com/Chain-Frost/hydrology-datapack/pull/19#issuecomment-7450193347)
verified these against the sealed profile's bound source and transformation
records, including the full local CC BY 4.0 text. The actual new public
candidate must retain the reviewed source terms and exact bindings. This documentation
notice does not replace the actual local source notices required in the
pack. See the [admission checkpoint](ARR_TEMPORAL_PATTERN_ADMISSION.md).
