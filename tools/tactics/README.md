# The tactic steps: `diagrams/src/tactics.json`

Posters T1 and T2 read one derived file, `diagrams/src/tactics.json`: the tactic steps written in riemann-masullo's
Lean source, counted from its text. It is written outside the poster build, at every move of `MASULLO_COMMIT`
and after `diagrams/src/deps.json` is rebuilt, by `build-tactics.py` here, and pinned by `TACTICS_SHA256` in
`diagrams/src/rm.py`. `meta.json` beside this file records what it was read from.

No Lean is built and nothing is elaborated. The reading is that of the `reading-tactics` skill of the
`proof-posters` plugin (riemann-diagrams): its `scripts/count-tactics.py` finds the declarations of each `.lean`
file and the word that opens each tactic step, by a lexical rule that its docstring states, with each case the
rule misreads. A count is of words as written, not of what a tactic did.

## At `92d03a6` (2026.12.03)

| | |
|---|---|
| Pin | `MASULLO_COMMIT` = `92d03a684e51c46cbe466ba47d71c1f8c3b335ac`, with no `.lean` file changed or untracked |
| Read | every `.lean` file of the checkout outside `.lake/`: 684 files (675 under `RiemannMasullo/`, 152 of them vendored under `External/`; `Statements.lean`, `Main.lean`, `Challenge.lean`; 1 under `RiemannMasulloClassField/`; 5 under `scripts/`). Their names and hashes sum to `files_sha256` = `98038ff6…` |
| Rule | rule 2 of `count-tactics.py`, from `proof-posters` 0.5.0 (tag `proof-posters-v0.5.0`, riemann-diagrams `3306a66270`); the script's sha256 is `d7fa6786…`, the same in the installed plugin and at that commit |
| Families | `families.toml` here, sha256 `6397829d…`: the plugin's (`5aaf1912…`) with 30 words added |
| Counted | 22,854 declarations, 19,002 of them with a tactic block; 352,760 steps, 351,809 in a family and 951 under 105 words that no family holds; the token `sorry` 14 times. About 6 s on an Apple-silicon laptop |
| Written | `tactics.json`, 64 kB, summaries only; `TACTICS_SHA256` = `d08b4af7…` |
| Repeated | twice, byte-identical |
| Against `deps.json` | 22,487 of its 22,569 declarations are named by the rule under the same module and name, each on the same line. The rule has the other 82 on the same line under another name (79) or with no name, the name being on the next line (3). 367 declarations of the rule's are not in `deps.json`: 28 in files it does not read, 268 instances with no name, 42 written `name.{u}`, and 29 in vendored code whose namespace the rule builds otherwise |
| Counted by eye | `RiemannMasullo.riemannHypothesis` (`Ch13_ZerosHecke/Targets.lean:173`, a term: 0 steps), `RiemannMasullo.dedekindZeta_zeros_re` (line 114: 3 steps), and the first 42 lines of the declaration with the most steps, `infiniteEigendistribution_eq_zero_of_gaussian_proof` (`Ch03_IdelicZeta/Sec4.lean:5349`: 27 steps). Each agreed with the script. The rest of that declaration's 395 steps was not counted by eye |

## The families file

`families.toml` is the plugin's `references/families.toml` with 30 words added, each on a line marked "added
here". They are the tactics among the 135 words that the plugin's file left unclassified at this pin, holding 1,198 of its 2,149 unclassified steps. Each was looked up
on 2026.12.03 in the sources the pin fixes, Lean `v4.36.0` (`Init/`) and Mathlib `fc4f59e577fe`
(`Mathlib/Tactic/`), where it is defined as tactic or conv syntax. The three `with_…` words are combinators, so
the tactic that follows one is now a step: the total rose from 352,124 to 352,760.

What stays unclassified, 951 steps under 105 words, was read word by word:

- `lit`, 706 steps, all in vendored code (`External/ZetaLab/HardyFirstZero/Boxes.lean`): a function applied
  after `=>` in the arms of a term-mode `match`. A misreading the script's docstring names.
- Structure fields written with arguments after a tactic block (`map_mul'`, `map_smul'`, `map_add'`,
  `right_inv` …), and terms that open a line at the column of a step (`finiteLocalEulerFactor`, `n`, `B` …).
  Misreadings.
- `open … in` (8), `solve` (1) and `field` (1): tactics, left out. `open` would make the name after it a step.

No tactic is defined in riemann-masullo's own files: no `macro`, `syntax` or `elab` was found under
`RiemannMasullo/`.

## The runbook

1. **The checkout.** riemann-masullo at `MASULLO_COMMIT`, with no `.lean` file changed or untracked. No build is
   needed.
2. **`deps.json` first**, if the pin moved (`tools/deps/README.md`): the tool compares its declarations with
   those of `deps.json` and records `DEPS_SHA256`.
3. **The plugin's skill.** The `reading-tactics` folder of `proof-posters`, at the release `.claude/settings.json`
   pins: in an installed plugin, `skills/reading-tactics/`; or the release's
   `proof-posters-<version>-reading-tactics.zip`, checked against its `SHA256SUMS`.
4. **Count.**
   ```sh
   uv run python tools/tactics/build-tactics.py --checkout ../riemann-masullo --skill <reading-tactics folder>
   ```
   It writes `diagrams/src/tactics.json` and `tools/tactics/meta.json` and prints the latter with the totals.
5. **Read what no family holds.** `unclassified` in `tactics.json`, from the top. A tactic goes into
   `families.toml`, marked as added, and the count is run again; a misreading stays. If the rule's number or the
   script's hash in `meta.json` moved, read the script's docstring for what changed.
6. **Pin it.** Set `TACTICS_SHA256` in `diagrams/src/rm.py` to `meta.json`'s `tactics_sha256`, regenerate, and
   record what each failing check of T1 and T2 now reads (proof-posters:moving-pins).

## What the file does not hold

- **What a tactic did.** A step is a word: `simp` once may close one goal or forty.
- **Proofs written as terms.** A declaration with no `by` has no steps; 3,852 of the 22,854 have none.
- **A tactic run inside another**, or what a macro expands to.
- **A row per declaration.** The file holds totals, the 30 files and the 24 declarations with the most steps, and
  the findings. A step count for every declaration is not kept.
- **Axioms.** Whether a `sorry` in the text is a `sorryAx` in a term is `deps.json`'s to say; T1 compares the two.
  `native_decide` and `admit` are not written at this pin; which axioms a term uses was not read.
