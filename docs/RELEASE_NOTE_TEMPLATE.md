# Release-note template

Lead with the direct download. Keep the Toolkit installer separate. See the
[1.3.0 preparation and checks](DIRECT_DOWNLOAD.md) for the first layout change.

````markdown
<!-- GitHub title: Datapack v<version> -->

[**Direct data — <bytes> bytes**](<direct asset URL>)

<Describe datasets and coverage.> Extract once into an empty folder, then open
`pmp-gis.qgs`. The file inventory, hashes, notices and verification records are
under `profiles/complete/`. Check applicability and source terms before use.

## PMP Toolkit

[Installer ZIP — <bytes> bytes](<installer URL>) · [Index](<index URL>) ·
[Configuration](<project URL>)

Download those three files together if using [Toolkit](<verified build URL>).
Keep the ZIP sealed. <Give the exact tested install and verify commands.>

[Asset sizes and SHA-256 hashes](<checksums URL>)
````

Verify draft assets, extracted paths, hashes and the installed Toolkit pairing.
Follow the [release procedure](DISTRIBUTION.md#review-and-release-sequence).
Preserve prior tags, asset digests and attestations.

Before approval, save the exact reviewed Markdown with LF line endings
under `.github/releases/vMAJOR.MINOR.PATCH.md`. Match the staged title,
note hash and complete asset inventory to the adjacent JSON record.
Keep the direct extraction and sealed Toolkit commands separate. Follow
the [publication procedure](DISTRIBUTION.md#publishing-a-verified-draft-through-an-approval-pr)
to record verification and change the primary link only after publication.
