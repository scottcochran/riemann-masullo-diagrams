# riemann-masullo-diagrams

Generated SVG posters of what riemann-masullo's Lean formalisation of Masullo's *The Music of the Primes* rests
on, read from riemann-masullo at a pinned commit and from a dependency file derived from it. The build fails when
the sources no longer say what a poster draws. `README.md` says what each poster shows, `diagrams/README.md` what
is checked, `PLAN.md` what is planned, decided and done. This repository is independent of riemann-masullo.

## Rules every change keeps

From `PLAN.md`, "Rules the design keeps". Read them there in full before changing a poster.

1. Every node is read from the files at build time. A poster's own words are marked as its own.
2. What is drawn is checked: each poster records what it expects as module-level literals, compared both ways.
3. The sources are pinned (`MASULLO_COMMIT`, `PAPER_SHA256`, `DEPS_SHA256`, `TACTICS_SHA256` in
   `diagrams/src/rm.py`). Moving one is deliberate: bump, regenerate, fix what the checks report.
4. The output is deterministic, and CI fails on the first byte that differs.
5. The poster build builds no Lean. `diagrams/src/deps.json` is derived outside it (`tools/deps/README.md`), and
   so is `diagrams/src/tactics.json`, counted from the source text (`tools/tactics/README.md`).
6. Standard library only for the posters, on Python 3.12+.
7. The light page is the content's mean luminance (`diagrams/PAGE.md`).
8. An erratum is drawn with its Checked value and no stronger claim, beside the quoted "No entry has been reviewed
   by a specialist".
9. The manuscript is read, through riemann-masullo's transcription checked against `PAPER_SHA256`, and its
   bibliography is followed. Its sentences are not quoted.
10. A cone is of the formalisation and a citation is of the paper, and each poster says which it draws.

And:

- **Never loosen a check.** Fix a failure by recording what the source now says, traced to a source line.
- **Never touch a published release or tag.** A wrong release gets a successor. The custodian (scottcochran)
  signs and pushes tags. Draft the message; don't push.
- **Stage files by name**, never a directory. Keep notes out of the tree.
- Run Python with `uv run`. The generator is `uv run python diagrams/gen-diagrams.py`. Any WARNING or ERROR is a
  failure. An exit of 1 with a NOTE means anchors moved: run it again, so that the links follow.
- The source is a sibling checkout, `../riemann-masullo`, or `RIEMANN_MASULLO`. CI's sparse checkout holds
  `comparator.json`, `Main.lean`, `ERRATA.md`, `paper/README.md`, `lean-toolchain`, `transcription/README.md` and
  `transcription/chapters/` (`rm.READS`).
- To look at a poster in both themes: `tools/look.sh OUT_DIR diagrams/M1-*.svg` (headless Chrome).

## House style

As riemann-diagrams': plain and exact. Give numbers with what they count ("7 of the 22,569 declarations"), name
pins by name and value, and say what was not checked. No praise words, no hype. Commit subjects are
`<area>: <what changed>` or `Phase <n>: <poster>, <what it shows>`. The body says what moved and what the build now
checks.

## Skills

The method is the `proof-posters` plugin from riemann-diagrams, enabled by `.claude/settings.json` and configured
by `proof-posters.toml`. The settings pin it: the marketplace's `ref` is the plugin's release tag,
`proof-posters-v0.5.0` (riemann-diagrams commit `3306a66270`). To move to a later release, change the `ref` to its
tag and read the tag message for what a project has to do.

| Skill | When |
|---|---|
| `proof-posters:moving-pins` | riemann-masullo moved; `MASULLO_COMMIT`, `PAPER_SHA256`, `DEPS_SHA256` or `TACTICS_SHA256` fails |
| `proof-posters:linking-papers` | B1 fails on an entry with no link record, or a record naming no entry |
| `proof-posters:extracting-lean-deps` | `diagrams/src/deps.json` must be rebuilt (`tools/deps/README.md`) |
| `proof-posters:reading-tactics` | `diagrams/src/tactics.json` must be counted again, after `deps.json` (`tools/tactics/README.md`); T1's `UNCLASSIFIED` fails |
| `proof-posters:recording-expectations` | a poster is added or changes what it reads, draws or says |
| `proof-posters:cutting-releases` | a release is due (PLAN.md, Phase 6) |
| `proof-posters:linking-posters` | posters are linked, a link lands on nothing, or a target is not framed when opened; `check-links.py` holds `[links]` in `proof-posters.toml` |

`proof-posters:linking-papers` keeps `diagrams/src/papers.toml`, the links B1 draws for the manuscript's
bibliography (`[papers]`); `tools/link-papers.py` is its batch, and keeps every `via = "hand"` entry. The papers
`ERRATA.md` itself links are carried as it gives them.
