# Release record

Keep one private record per project and version. Start from this template, fill verified facts only, and use the saved record to resume. Prefer a short table in chat for a simple audit. Save a private Markdown receipt for a multi-surface release. Keep the record outside the frozen ZIP. Publish evidence about the process only when the user wants it public.

```markdown
# [Title] · [Version]

[One sentence on what the work establishes, with scope and limitations.]

| Decision | Evidence |
| --- | --- |
| Request, scope, permitted destinations | [User instructions and exclusions] |
| Author, date, rights, visibility | [As approved for this work] |
| Reviewed source | [Revision or input digest, provenance, exclusions] |
| Named artifact | [Filename, size, SHA-256, location of the preserved copy] |
| Reproduction | [Runtime, command, observed result, limitations and test log] |

## Human and agent contributions

| Step | Human decision or action | Agent action | Independent evidence or open question |
| --- | --- | --- | --- |
| Research | | | |
| Tests and packaging | | | |
| Rights and authorization | | | |
| Publication | | | |
| Verification | | | |

## Publication evidence

| Surface | State | Identifiers and observations | Next action |
| --- | --- | --- | --- |
| GitHub | | Repository, tag, tagged commit, build run, published URL, named asset hash | |
| Zenodo | | Record, version DOI, all-versions DOI, rights, public download hash | |
| Research website | | Production URL, deployment revision, links, live ZIP hash if hosted | |

## Citation

[Creator, first publication date, title, version, resource type, archive, version DOI.]

## Resume

[Time and zone checked, unresolved issue, last completed operation, exact first read to make on resume. State what remains unverified.]
```

Use `planned`, `draft`, `published`, `verified`, `blocked` or `out of scope` per destination. Preserve a live link and the observed publication even when verification fails. Keep authority separate from these states. A prior receipt alone never authorizes a new action. Record the source of each claim, including whether the same agent ran both steps. Distinguish a hosted CI rerun from independent scientific replication. Only describe sign-in as a human or agent action. Omit private sign-in identifiers, challenges, codes, cookies, recovery URLs and private screenshots.

## Public example for comparison

Use this example only to identify the earlier workflow or rehearse a read-only audit. Replace all values for new work. For Content-Addressable Meaning v0.1.0, the human supplied the idea, chose the research placement, requested publication, chose all rights reserved and completed authentication. The agent helped implement and test a controlled-language prototype, prepared the archive and citation, published it and checked the downloads. The generated examples and simulated observations did not establish general paraphrase accuracy. The repeatable part of the process was the evidence connecting these actions.

- [Tagged GitHub release](https://github.com/noblebrendon-cloud/content-addressable-meaning/releases/tag/v0.1.0) at `3cd86be6b431e9649050fdeb2db3cf1edfc8d382` and [hosted tests](https://github.com/noblebrendon-cloud/content-addressable-meaning/actions/runs/49970986696).
- [Version DOI](https://doi.org/10.5281/zenodo.25315015), [all-versions DOI](https://doi.org/10.5281/zenodo.25315014) and [research page](https://brendonrcoleman.com/public-architecture/content-addressable-meaning/).
- `Content-Addressable-Meaning-v0.1.0.zip` contained 17 files and 37,653 bytes. Its SHA-256 was `584996e3c3d3b535c3d5d734189773202e982e4ec7def70045badb6983ea9126`. The tagged source predates the DOI links on the default branch. Keep that distinction during comparisons.
