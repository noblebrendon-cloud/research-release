# Source record for version 1.0

The author requested that Research Release be used to release its own instructions and tool. This edition preserves two groups of inputs.

1. The five files in `research-release/` were copied unchanged from the author's working skill. The SHA-256 of [SKILL.md](../research-release/SKILL.md) is `b19a753d32f9e9b7d7931a14b2f42531713f5ae8995185f286488d11cb6264f1`. The SHA-256 of [release_zip.py](../research-release/scripts/release_zip.py) is `fdda7894bdc4057970b02eda400d6844f0271df7a729070039dac24c1a88aff6`.
2. The handbook and two JSON records in `docs/` are the original files from the [public Methods site at revision 0b84f62](https://github.com/noblebrendon-cloud/noblebrendon-cloud.github.io/tree/0b84f6222290e0f42d0f69f892219ecb19ddf048/downloads/research-release/v1.0). The handbook cites the web edition. The identifiers in the example describe the earlier software experiment.

The README, rights notice, citation file, tests, test log, source record, verifier and manifest were prepared for this archive. The test suite is a fresh, reproducible check of the packaged helper. The historical rehearsal described in the handbook remains a separate observation. The GitHub workflow and Git checkout settings are outside the named ZIP.

## Evidence boundaries

[SHA256SUMS.txt](../SHA256SUMS.txt) covers every member except the manifest itself. The release notes carry the digest of the completed ZIP. The DOI was reserved before packaging so the citation could travel with the file. The Zenodo landing page establishes whether the deposit was published.

Packaging uses a static, reviewed staging directory, a fixed filename and a date of 2026-12-17. Only the reviewed regular files are included. The helper can reject some risky filenames but cannot inspect the meaning or sensitivity of their contents. Keep private inputs, credentials and operational receipts outside the release directory.
