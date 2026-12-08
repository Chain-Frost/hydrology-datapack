# Release-note template

Use the reviewed inventory and exact installed compatibility receipt. Lead with
one data ZIP. Link one JSON inventory with dataset paths, SHA-256 digests and
file sizes. Put the installer profile, its detached index and its configuration
inside the data ZIP. Link an optional downloader for scripts.

````markdown
<!-- GitHub title: Datapack v<version> -->

[**Download Datapack v<version> — <size>**](<ZIP asset URL>)

<Describe the datasets and their coverage in one sentence.>

[Dataset inventory and SHA-256 hashes (JSON)](<inventory asset URL>)

## Download and unpack from a script

Save [download-datapack.py](<script asset URL>) and run:

```sh
python download-datapack.py
```

<Explain where the files are extracted and link the exact verified consumer
release or build for Toolkit installation.>

<Give the material coverage and applicability limits. Point to the delivered
source notices and linked verification evidence.>
````

Verify the draft ZIP, downloader, inventory, dataset paths and Toolkit pairing.
Check that each distinct payload is included once. Follow the
[release procedure](DISTRIBUTION.md#review-and-release-sequence) for review and
publication. On an existing release, verify that a title or notes edit preserves
the immutable tag, asset digests and attestation.
