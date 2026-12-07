# Release-note template

Use the template below for the GitHub release page. Fill it from the reviewed inventory and the exact installed compatibility receipt. Use decimal kB or MB for download sizes and keep exact byte counts in the inventory. For every profile, link its actual versioned ZIP and matching detached index. Include each required companion and label optional downloads.

Use [v2 profile names](CONTRACT.md#identity-and-storage) for new profiles. Preserve existing pinned filenames when updating a published page. Allow enough detail to choose a dataset and install it. Link review and validation records for the details.

```markdown
<!-- GitHub title: Hydrology Datapack v<pack-version> — <dataset and coverage> -->

<Describe the dataset, its geographic or method coverage and the engineering task it supports. Link any companion or earlier release users may need.>

## Downloads

| Dataset | ZIP size | Download | Verification index | Contents |
| --- | ---: | --- | --- | --- |
| <Plain-language dataset name> | <size> | [ZIP](<actual asset URL>) | [Index](<matching index URL>) | <Scope and required companions> |

[SHA-256 checksums](<asset URL>) · [Reviewed inventory](<asset URL>)

## Installation

1. Install [<tested consumer version>](<exact software release URL>) using <supported environment>.
2. Download the required ZIPs and matching indexes. Verify the index against <its independently reviewed pin>.
3. Follow the [installation guide](<version-pinned guide URL>) for <data root, registry and companion setup>. State whether installation from local files supports offline use.

<Add a tested copy-ready command or link to one in the version-pinned guide.>

## Coverage and limitations

<Give material geographic, method, duration, event and data exclusions. State the checks needed before project use.>

## Sources and verification

<Point readers to the delivered source notices and transformation records.>

[Source and terms](<link>) · [Independent review](<link>) · [Installed compatibility](<link>)
```

Before publication, check download links, asset sizes, indexes, exact software versions and the installation instructions against the reviewed draft. Follow the [verified draft procedure](DISTRIBUTION.md#review-and-release-sequence) for new releases. For an existing release, compare the release ID, resolved tag, prerelease and draft status, immutable flag, asset IDs and digests, and signed attestation before and after editing the title and notes.
