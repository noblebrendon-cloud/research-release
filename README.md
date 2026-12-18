# Research Release

**Brendon R. Coleman · Version 1.0 · December 17, 2026**

[Version DOI](https://doi.org/10.5281/zenodo.25366675) · [Method](https://brendonrcoleman.com/methods/research-release/) · [GitHub release](https://github.com/noblebrendon-cloud/research-release/releases/tag/v1.0) · [Handbook](docs/Research_Release_Handbook_v1_0.pdf)

How can a reader tell whether the ZIP they downloaded is the one the author approved? Research Release pairs a single named archive with a record of the decisions, checks and publication steps behind it. A human chooses the work, destinations and rights. An agent can prepare the package, publish within that scope and check what each service actually served.

## What is here

| Path | Purpose |
| --- | --- |
| [research-release/SKILL.md](research-release/SKILL.md) | The agent instructions. The complete skill is the five-file `research-release/` directory. |
| [release_zip.py](research-release/scripts/release_zip.py) | An offline Python command for inventory, packaging and comparison. It has no publishing or sign-in functions. |
| [Handbook](docs/Research_Release_Handbook_v1_0.pdf) | Three pages covering the process, a release example and recovery after interruption. |
| [Blank record](docs/release-record.json) and [worked record](docs/worked-release.json) | The same fields before and after a release. Keep working records private by default. |
| [Test run](evidence/test-results.txt) and [tests](tests/test_release.py) | The captured output and 27 reproducible checks for this helper. |
| [Source record](evidence/sources.md) | What was preserved and what was added to publish this edition. |

## Check this release offline

Download **Research-Release-v1.0.zip** from [GitHub](https://github.com/noblebrendon-cloud/research-release/releases/download/v1.0/Research-Release-v1.0.zip) or [Zenodo](https://doi.org/10.5281/zenodo.25366675). GitHub also generates two source bundles with different packaging. Compare the named file to the SHA-256 in the release notes before extraction. Review the source before executing it.

The following commands assume Linux, Python 3.12, the standard library, and a working directory at the root of the extracted package. Keep the ZIP one directory above it.

```sh
python3 -I -B verify_release.py
```

The verifier checks the listed files, runs the tests, then packs the release twice in separate temporary directories. To compare a rebuild with the actual published bytes as well, run this command in the same directory.

```sh
python3 -I -B verify_release.py --archive ../Research-Release-v1.0.zip
```

The helper supports Python 3.10+. The original build used CPython 3.12.16 and zlib 1.4 on Linux. Compression may vary across runtime versions. For a downloaded file, always check the published digest directly. The internal manifest cannot authenticate itself.

## What the checks establish

The tests exercise the local command, including a changed file of the same size, replay with a changed timestamp, a one-byte mismatch and two arguments that point to the same file. The verifier uses this release’s own copy of the helper. The agent instructions still require human judgment, credentials and explicit publication authority. They do not constitute an autonomous publishing service.

The [worked example](docs/worked-release.json) covers **Content-Addressable Meaning v0.1.0**. Its software DOI, 62 tests and ZIP digest belong to that separate experiment. The helper tests cannot establish scientific validity, authorship, permission or reliability across other agents and repositories.

## Cite this workflow

Coleman, Brendon R. (2026). *Research Release* (Version 1.0) [Workflow]. Zenodo. https://doi.org/10.5281/zenodo.25366675

Brendon R. Coleman directed the work, chose the destinations and retained all rights. ChatGPT assisted with the workflow, code, tests, documentation and execution of the authorized release.

[© 2026 Brendon R. Coleman. All rights reserved.](RIGHTS.txt)
