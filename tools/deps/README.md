# The dependency data: `diagrams/src/deps.json`

Every poster reads one derived file, `diagrams/src/deps.json`: for every user-written declaration of
riemann-masullo's library, `Statements.lean` and `Main.lean`, its kind, module, line, whether its term uses
`sorryAx`, its `Paper:`, `Gap:` and `Classical input:` lines, and the declarations its statement and its proof
use. It is written outside the poster build, at every move of `MASULLO_COMMIT`, by `build-deps.py` here, and
pinned by `DEPS_SHA256` in `diagrams/src/rm.py`. `meta.json` beside this file records what it was read from.

No Lean is compiled by this repository. The data is read by riemann-masullo's own `scripts/progress/Deps.lean`
(the program behind its progress page) from the compiled library, which comes from riemann-masullo's CI.

## At `92d03a6` (2026.12.03)

| | |
|---|---|
| Pin | `MASULLO_COMMIT` = `92d03a684e51c46cbe466ba47d71c1f8c3b335ac` (2026-12-02 22:50 −08:00), the head of `main` when read, 46 commits after the previous pin, `72a10ff` |
| Toolchain, Mathlib | `leanprover/lean4:v4.36.0`, Mathlib `fc4f59e577fe` (`lake-manifest.json`), both as at `72a10ff` |
| Compiled library | artifact `main-state` 15694545130 of riemann-masullo's "Main state" run 47053083570, built at `92d03a6` (incrementally, from the saved build of `145f587`). Zip 629 MB, `sha256:cd21a609…`, which matched GitHub's digest; `build.tar.zst` `d11954ed…`, 3.3 GB unpacked. The artifact expires after one day |
| Read | 659 modules (657 under `RiemannMasullo/`, then `Statements`, `Main`) in one call to `Deps.lean`: 48,555 constants, 31 MB; the read and the fold together took 101 s on an Apple-silicon laptop |
| Folded | 22,569 user declarations, 7 open, 162,918 direct uses; `deps.json` 7.6 MB, `DEPS_SHA256` = `a39ffc62…`. First folded by build.py's rule as `2f95996a…`, with 166,134 direct uses; folded again from the same raw export when the rule changed (below), with the same declarations |
| Repeated | the read twice, with the raw export and `deps.json` byte-identical; the fold by the changed rule twice, byte-identical |
| Against the previous file | 1,255 declarations added and 28 removed (21,342 before). 9 of the 16 then open are open no longer, and none is newly open. They are the 6 that were classical inputs, of which 5 are now proved theorems and `spectralLineJet_rational_critical_zero_count` is no longer a declaration; and 3 gaps in `_Isolated` files of Chapters 10 and 12, of which 2 are proved and `Isolated.spectralStripConvolution_finiteGram_bound` is now a definition, a proposition that the theorems using it take as a hypothesis (ERRATA.md, line 121). `grep` finds exactly 7 `sorry` in the library's source |
| Cross-check | `check_reach`, for every declaration (below). For one, `Printed.orbitalTracesOnPaleyWienerLevels_false`, Lean was asked: `#print axioms` gives `propext`, `Classical.choice`, `Quot.sound` and no `sorryAx`. riemann-masullo's own `Library` class was not run at this pin |

At `72a10ff` (2026.11.25): artifact `main-state` 14988454572 of run 45538898020, 587 modules, 46,003 constants,
21,342 declarations, 16 open, by build.py's rule; `DEPS_SHA256` = `1b9e9843…`. riemann-masullo's own `Library`
class (`build.py`) gave, on the same rows, 21,329 declarations of the library (21,342 less the 13 of `Statements`
and `Main`), 16 open, no notes.

## The runbook

1. **The checkout.** riemann-masullo at `MASULLO_COMMIT`, with no local changes to `RiemannMasullo/`,
   `Statements.lean`, `Main.lean` or `scripts/progress/` (the tool checks both).
2. **Mathlib's build.** In the checkout: `lake exe cache get`. About 5 GB into `.lake/packages/`, a few minutes.
3. **The library's build**, either of:
   - **The CI's saved build**, if the pin is a recent commit of `main`: its "Main state" run uploads `main-state`
     (the whole `.lake/build`) and keeps it one day.
     ```sh
     gh api 'repos/mccorvie/riemann-masullo/actions/artifacts?name=main-state&per_page=20' \
       --jq '.artifacts[] | [.id, .workflow_run.head_sha, .expired, .digest] | @tsv'
     gh api repos/mccorvie/riemann-masullo/actions/artifacts/<id>/zip > main-state.zip   # in an empty directory
     unzip main-state.zip                       # build.tar.zst, meta.json (its "sha" must be the pin)
     zstd -dc build.tar.zst | tar -tf - | grep -v '^build/'   # must print nothing
     zstd -dc build.tar.zst | tar -xf - -C <checkout>/.lake
     ```
     Check the zip against the artifact's `digest` first.
   - **A build**, otherwise: `lake build RiemannMasullo Main` in the checkout. Not timed here; riemann-masullo's
     CI builds it from scratch in just under an hour (its `main_state.yml`).
4. **Read and fold.**
   ```sh
   uv run python tools/deps/build-deps.py --checkout ../riemann-masullo --data <data dir> \
     --artifact "<what step 3 used, with its digests>"
   ```
   `<data dir>` is outside the repository; it receives `deps-raw.ndjson`, the sorted output of `Deps.lean`. The
   tool writes `diagrams/src/deps.json` and `tools/deps/meta.json` and prints the latter. `--fold-only` reuses the
   raw file.
5. **Pin it.** Set `DEPS_SHA256` in `diagrams/src/rm.py` to `meta.json`'s `deps_sha256`, regenerate, and record
   what each failing check now reads (proof-posters:moving-pins). Compare `decls` and `open` with the previous
   `meta.json` and explain a large swing from the upstream diff first.

## What the fold does, and where it could be wrong

- **Which constants are declarations** is riemann-masullo's rule (`build.py`, `Library._find_user_declarations`):
  a declaration keyword stands between the start of the constant's range and its name in the source. The rest
  (`_proof_n`, matchers, projections, anonymous instances) are folded into the declaration that owns them.
- **A use is followed through every constant no person wrote**, to the declarations its own type and body name.
  This is not `build.py`'s rule, from 2026.12.03. `build.py` (`Library._closure`) stops at a constant another
  declaration owns and records a use of the owner. Lean shares auxiliary constants: `globalStripGeometricKernel`
  names `globalLineSpectralKernel._proof_2` and not `globalLineSpectralKernel`, so by `build.py`'s rule it rested
  on everything `globalLineSpectralKernel` does, an open declaration among it. At `92d03a6` that rule put an open
  declaration below 19 declarations whose terms reach none, and drew 4,525 direct uses the terms do not have,
  while missing 1,309 they do have, in 3,901 declarations. The same was true of the file at `72a10ff`: there too
  the constants below `Printed.orbitalTracesOnPaleyWienerLevels_false` name no `sorryAx`. An owned constant now
  counts as a use of its owner only when its own term names `sorryAx`.
- **The fold is compared with the constants, for every declaration** (`check_reach`): a declaration is open or has
  an open declaration below it in `deps.json` exactly when its constant, or one it owns, reaches a constant whose
  term names `sorryAx` in the raw export. The tool stops on a difference. Run on the file folded by `build.py`'s
  rule, it names the 19. It compares reaching something open, not each direct use.
- **Open** means its term, or that of a constant it owns, names `sorryAx`. `build.py` prefers the build's
  `declaration uses sorry` warnings, which a saved build does not carry. At `92d03a6`, 7 declarations are open,
  and `grep` finds exactly 7 `sorry` in the library's source.
- **A `sorryAx` in a constant no declaration owns** would be lost by the fold; the tool stops if it finds one.
- **`Challenge.lean` is not read**: it declares the same seven root names as `Main.lean`, so the two cannot be
  loaded into one environment. comparator.json names the targets.
- **`RiemannMasulloClassField` is not read**: it is a separate library that `RiemannMasullo` does not import, and
  the saved build does not include it.
- **`Deviation:` lines** are kept for the 1,471 declarations whose docstring has a line starting with
  `Deviation:`. Six more docstrings use the word inside a sentence; they are not counted.
- **A docstring's description** (`summary`) is the paragraph after its `Paper:` reference, or from its start,
  cut at a blank line or at a line that opens a labelled part (`Deviation:`, `Gap:` …). A paragraph that is
  itself labelled gives none.
- **Vendored code** (`RiemannMasullo/External/`) is in the file, marked by its module. The posters count it apart
  and draw none of it (PLAN.md, Open, 3).
