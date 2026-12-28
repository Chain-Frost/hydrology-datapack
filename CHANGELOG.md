# Changelog

## Unreleased

- Routine Windows Python 3.11-only CI under #12/#13; source compatibility remains Python 3.11–3.14.
- Documentation reconciliation only; no change to released payloads or manifests.

## 1.3.1 — GSAM pre-burst supplement

- Add five Coastal and four Inland historical annual pre-burst series with source notices and verification records ([#29](https://github.com/Chain-Frost/hydrology-datapack/issues/29)). Use the separate v2 profile with PMP Toolkit 0.1.3. The complete profile and direct download remain available under v1.3.0.

## 1.3.0 — 21 December 2026

- [Download the data and QGIS project](https://github.com/Chain-Frost/hydrology-datapack/releases/tag/v1.3.0) and extract once (#24). Six QGIS layer-tree paths were corrected. Dataset bytes and the separate v1.2.0 Toolkit assets are unchanged.
- GitHub Actions now verifies and publishes an existing draft after the owner merges a dedicated approval PR (#27).

## 0.1.0-public.3 — 1 December 2026

- [Immutable public prerelease](https://github.com/Chain-Frost/pmp-datapack/releases/tag/v0.1.0-public.3) at `ef694013d6a346d6a424ed25d23b796a9a6060d6`: all 20 accepted prepared resources in seven profiles, separate QGIS companion, reviewed inventory and checksums.
- Payloads unchanged from sealed dist.3; analytic ellipse parameters and exact source notices, links and transformation records retained.
- [Release receipt](https://github.com/Chain-Frost/pmp-datapack/issues/11#issuecomment-7296341904) records both-runtime offline installed acceptance with Toolkit 0.1.0.dev1, identical reproducible ZIP/index pairs, QGIS readback and independent draft rehash.
- Supersedes partial public.1/public.2 selections for new installations without modifying those releases.

## Foundation (historical)

- v1 manifest and detached-index contracts, deterministic builder, synthetic fixtures and offline compatibility tests.
- Canonical preparation/release ownership; Toolkit runtime installer/API.
- Synthetic fixture versions begin at `0.1.0-synthetic.1`.
