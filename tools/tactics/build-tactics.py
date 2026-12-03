#!/usr/bin/env python3
"""Write diagrams/src/tactics.json, the tactic steps written in riemann-masullo's Lean source, and
tools/tactics/meta.json beside this file.

    uv run python tools/tactics/build-tactics.py --checkout ../riemann-masullo --skill SKILL_DIR

Run outside the poster build, by hand, at every move of MASULLO_COMMIT and after diagrams/src/deps.json is rebuilt;
tools/tactics/README.md is the runbook. SKILL_DIR is the `reading-tactics` folder of the proof-posters plugin
(riemann-diagrams): its `scripts/count-tactics.py` does the reading, and its docstring states the lexical rule and
each case the rule misreads. The words are sorted by `families.toml` beside this file. No Lean is built and
nothing is elaborated: a count is of words in the text.

The checkout must be at MASULLO_COMMIT with no `.lean` file changed or untracked, and diagrams/src/deps.json must
have DEPS_SHA256; otherwise the tool stops. Every `.lean` file of the checkout outside `.lake/` is read.

The file holds summaries, not a row per declaration:

- `totals`, as count-tactics.py gives them, with `tactic_declarations` (declarations with at least one step) and
  `unclassified_words`;
- `families`, by steps: per family its sentence, its steps, the declarations with at least one of its steps, every
  word of it that was seen with its steps and declarations, and `never`, its words not seen;
- `unclassified`, the UNCLASSIFIED_TOP words no family holds with the most steps, each with the file and line of
  the first declaration that has it, and `unclassified_rest`, the words and steps beyond them; `attributes`, the
  ATTRIBUTES_TOP written most;
- `areas`: per part of the tree (`area` below) its files, declarations, declarations with a `by`, steps, steps by
  family and unclassified steps; `files`, the FILES_TOP files with the most steps, the same;
- `histogram`: the declarations with at least one step, by how many they have, in the buckets BUCKETS;
- `longest`: the LONGEST declarations with the most steps (steps, then file, then line), with module, line and
  steps by family;
- `findings`: every step of the families FINDINGS, with its word, file, module, declaration and line;
- `join`: the declarations rule 2 of the script names against the declarations of deps.json, by module and name
  (a private declaration by the name written). `both` counts those in both, with how many have a step and
  whether every one is on the same line in both; `deps_only`, by kind, those deps.json has that the rule names
  otherwise or not at all, and `deps_only_found`, where the rule has them: `same_line`, a declaration of the
  rule's on the same line under another name; `next_line`, one with no name on the line above (the name is
  written on the line after the keyword); `nowhere`, the rest in full; `counted_only`, those the rule names that deps.json lacks: `not_read`, by area, in a
  file deps.json does not read; `no_name`, declared with no name (the rule calls it `<kind>@<line>`); `dot`, whose
  name the rule ends with a `.` (it is written `name.{u}`, with a universe); and `other`, the rest in full, as
  module, name and line.

The area of a file is the directory of rm.chapter_of_module: `RiemannMasullo/<Dir>/…` and `RiemannMasullo/<Dir>.lean`
are `<Dir>`; any other file is its first path component, without `.lean`. Standard library only, Python 3.12+.
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = REPO / "diagrams" / "src" / "tactics.json"
META = HERE / "meta.json"
FAMILIES = HERE / "families.toml"
UNCLASSIFIED_TOP = 30
ATTRIBUTES_TOP = 13
FILES_TOP = 30
LONGEST = 24
BUCKETS = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]   # lower bounds: 1, 2–3, 4–7, …, 512 and more
FINDINGS = ("trust", "left-in")


def die(msg):
    sys.exit(f"build-tactics: {msg}")


def git(path, *args):
    r = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    if r.returncode:
        die(f"git {' '.join(args)} failed in {path}: {r.stderr.strip()}")
    return r.stdout.strip()


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def ranked(counter):
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def area(rel):
    parts = rel[:-len(".lean")].split("/")
    return parts[1] if parts[0] == "RiemannMasullo" and len(parts) > 1 else parts[0]


def private_stripped(name):
    """`_private.Mod.Ule.0.Ns.foo` -> `Ns.foo`: the name as written, which is what the rule reads."""
    m = re.match(r"_private\..*?\.0\.(.*)$", name)
    return m.group(1) if m else name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", required=True, type=pathlib.Path, help="riemann-masullo at MASULLO_COMMIT")
    ap.add_argument("--skill", required=True, type=pathlib.Path,
                    help="the reading-tactics folder of the proof-posters plugin")
    a = ap.parse_args()
    root, skill = a.checkout.resolve(), a.skill.resolve()
    sys.path.insert(0, str(REPO / "diagrams" / "src"))
    import rm

    script = skill / "scripts" / "count-tactics.py"
    if not script.exists():
        die(f"no scripts/count-tactics.py in {skill}")
    spec = importlib.util.spec_from_file_location("count_tactics", script)
    ct = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ct)
    if git(root, "rev-parse", "HEAD") != rm.MASULLO_COMMIT:
        die(f"{root} is not at MASULLO_COMMIT, {rm.MASULLO_COMMIT}")
    if git(root, "status", "--porcelain", "--", "*.lean"):
        die(f"a .lean file in {root} differs from the commit or is untracked")
    if sha256(rm.DEPS) != rm.DEPS_SHA256:
        die("diagrams/src/deps.json does not have DEPS_SHA256: rebuild it first (tools/deps/README.md)")
    deps = json.loads(rm.DEPS.read_text(encoding="utf-8"))
    if deps["commit"] != rm.MASULLO_COMMIT:
        die("diagrams/src/deps.json was read at another commit")

    data, family = ct.load_families(FAMILIES)
    combinators = set(data["families"]["combinators"]["tactics"])
    ignore = set(data["ignore"]["words"])
    files = sorted(f for f in root.glob("**/*.lean") if f.is_file() and ".lake" not in f.relative_to(root).parts)
    if not files:
        die(f"no .lean file under {root}")

    words, word_decls, fam_decls, attributes = (collections.Counter() for _ in range(4))
    areas = collections.defaultdict(collections.Counter)
    by_file = collections.defaultdict(collections.Counter)
    hist = collections.Counter()
    first_seen, longest, findings, counted, digest = {}, [], [], {}, hashlib.sha256()
    n_decl = n_by = n_tac = n_sorry = 0
    for f in files:
        rel = f.relative_to(root).as_posix()
        module = rel[:-len(".lean")].replace("/", ".")
        raw = f.read_bytes()
        digest.update(f"{hashlib.sha256(raw).hexdigest()}  {rel}\n".encode())
        text = ct.blank(raw.decode("utf-8"))
        n_sorry += len(re.findall(r"(?<![A-Za-z0-9_'.])sorry(?![A-Za-z0-9_'?!])", text))
        for m in ct.ATTRIBUTE.finditer(text):
            for part in m.group(1).split(","):
                ws = [w for w in part.split() if w not in ("local", "scoped")]
                if ws:
                    attributes[ws[0]] += 1
        tallies = [areas[area(rel)], by_file[rel]]
        for t in tallies:
            t["files"] += 1
        for kind, name, line, body in ct.declarations(text):
            heads, has_by = ct.steps(body, family, combinators, ignore)
            n_decl += 1
            n_by += has_by
            if (module, name) in counted:
                die(f"{rel}: the rule names two declarations {name}")
            counted[(module, name)] = (len(heads), line, kind)
            c = collections.Counter(heads)
            byfam = collections.Counter()
            for w, n in c.items():
                byfam[family.get(w, "unclassified")] += n
            for t in tallies:
                t["declarations"] += 1
                t["with_by"] += has_by
                t["steps"] += len(heads)
                for k, n in byfam.items():
                    t["family:" + k] += n
            if not heads:
                continue
            n_tac += 1
            words.update(c)
            word_decls.update(c.keys())
            fam_decls.update(byfam.keys())
            hist[max(b for b in BUCKETS if b <= len(heads))] += 1
            longest.append((-len(heads), rel, line, name, module, dict(sorted(byfam.items()))))
            longest = sorted(longest)[:LONGEST]
            for w in sorted(c):
                if w not in family:
                    first_seen.setdefault(w, (rel, line))
                elif family[w] in FINDINGS:
                    findings.append({"word": w, "family": family[w], "file": rel, "module": module,
                                     "declaration": name, "line": line, "steps": c[w]})

    fams = {}
    for name, entry in data["families"].items():
        seen = {w: {"steps": words[w], "declarations": word_decls[w]} for w in entry["tactics"] if words[w]}
        fams[name] = {"say": entry["say"], "steps": sum(v["steps"] for v in seen.values()),
                      "declarations": fam_decls[name],
                      "words": dict(sorted(seen.items(), key=lambda kv: (-kv[1]["steps"], kv[0]))),
                      "never": [w for w in entry["tactics"] if not words[w]]}
    uncl = ranked(collections.Counter({w: n for w, n in words.items() if w not in family}))
    classified = sum(v["steps"] for v in fams.values())

    def tally(t):
        return {"files": t["files"], "declarations": t["declarations"], "with_by": t["with_by"], "steps": t["steps"],
                "unclassified": t["family:unclassified"],
                "families": {k: t["family:" + k] for k in fams if t["family:" + k]}}

    # the rule's declarations against deps.json's, by module and the name as written
    in_deps = {(d["m"], private_stripped(d["n"])): d for d in deps["decls"]}
    if len(in_deps) != len(deps["decls"]):
        die("two declarations of deps.json have one module and written name")
    read_modules = {d["m"] for d in deps["decls"]}
    both = sorted(set(in_deps) & set(counted))
    deps_only = collections.Counter(in_deps[k]["k"] for k in set(in_deps) - set(counted))
    at = {(m, line): n for (m, n), (_, line, _) in counted.items()}
    found = {"same_line": 0, "next_line": 0, "nowhere": []}
    for m, n in sorted(set(in_deps) - set(counted)):
        line = in_deps[(m, n)]["l"]
        if (m, line) in at:
            found["same_line"] += 1
        elif "@" in at.get((m, line - 1), ""):
            found["next_line"] += 1
        else:
            found["nowhere"].append([m, n, line])
    only = sorted(set(counted) - set(in_deps))
    not_read = collections.Counter(area(m.replace(".", "/") + ".lean") for m, _ in only if m not in read_modules)
    only = [k for k in only if k[0] in read_modules]
    counted_only = {"not_read": dict(sorted(not_read.items())),
                    "no_name": sum(1 for _, n in only if "@" in n),
                    "dot": sum(1 for _, n in only if "@" not in n and n.endswith(".")),
                    "other": [[m, n, counted[(m, n)][1]] for m, n in only if "@" not in n and not n.endswith(".")]}
    join = {"deps": len(in_deps), "counted": len(counted), "both": len(both),
            "both_with_steps": sum(1 for k in both if counted[k][0]),
            "same_line": all(in_deps[k]["l"] == counted[k][1] for k in both),
            "deps_only": dict(sorted(deps_only.items())), "deps_only_found": found,
            "counted_only": counted_only}

    meta = {"masullo_commit": rm.MASULLO_COMMIT, "deps_sha256": rm.DEPS_SHA256, "rule": ct.RULE,
            "script": "skills/reading-tactics/scripts/count-tactics.py of the proof-posters plugin (riemann-diagrams)",
            "script_sha256": sha256(script), "families": "tools/tactics/families.toml",
            "families_sha256": sha256(FAMILIES), "files_sha256": digest.hexdigest()}
    out = {"about": "The tactic steps written in riemann-masullo's Lean source: the words that open them, counted "
                    "from the text of every .lean file by the lexical rule of the proof-posters plugin's "
                    "count-tactics.py and sorted by tools/tactics/families.toml. Written by "
                    "tools/tactics/build-tactics.py; the README beside it says how to rebuild it. No Lean was "
                    "built and nothing was elaborated: a count is of words as written, not of what a tactic did.",
           "commit": rm.MASULLO_COMMIT, "rule": ct.RULE, "families_sha256": meta["families_sha256"],
           "totals": {"files": len(files), "declarations": n_decl, "declarations_with_by": n_by,
                      "tactic_declarations": n_tac, "steps": sum(words.values()), "classified": classified,
                      "unclassified": sum(words.values()) - classified, "unclassified_words": len(uncl),
                      "sorry_tokens": n_sorry},
           "families": dict(sorted(fams.items(), key=lambda kv: (-kv[1]["steps"], kv[0]))),
           "unclassified": [{"word": w, "steps": n, "declarations": word_decls[w], "file": first_seen[w][0],
                             "line": first_seen[w][1]} for w, n in uncl[:UNCLASSIFIED_TOP]],
           "unclassified_rest": {"words": len(uncl[UNCLASSIFIED_TOP:]),
                                 "steps": sum(n for _, n in uncl[UNCLASSIFIED_TOP:])},
           "attributes": [{"attribute": w, "uses": n} for w, n in ranked(attributes)[:ATTRIBUTES_TOP]],
           "attributes_rest": len(ranked(attributes)[ATTRIBUTES_TOP:]),
           "areas": {k: tally(areas[k]) for k in sorted(areas)},
           "files": [{"file": k, **tally(by_file[k])} for k, _ in
                     sorted(((k, t["steps"]) for k, t in by_file.items()), key=lambda kv: (-kv[1], kv[0]))[:FILES_TOP]],
           "histogram": [{"from": b, "declarations": hist[b]} for b in BUCKETS],
           "longest": [{"declaration": name, "module": module, "file": rel, "line": line, "steps": -n,
                        "families": byfam} for n, rel, line, name, module, byfam in longest],
           "findings": sorted(findings, key=lambda x: (x["family"], x["file"], x["line"], x["word"])),
           "join": join}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    meta["tactics_sha256"] = sha256(OUT)
    META.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({**meta, "totals": out["totals"]}, indent=1))


if __name__ == "__main__":
    main()
