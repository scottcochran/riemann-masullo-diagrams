"""T2: where the tactic steps are. The steps of riemann-masullo's Lean source by directory and by file, how long
its tactic blocks run, and the declarations counted against those of deps.json.

Reads diagrams/src/tactics.json (rm.read_tactics), the same count as T1: the words that open tactic steps in the
text of every `.lean` file at MASULLO_COMMIT, sorted into families. Laid out as the directories with each one's mix
of families, the files with the most steps, how many steps a declaration's tactic block has, the declarations with
the most, and the declarations the rule names against the declarations deps.json holds. Nothing was elaborated.

Every value below is compared with the file, both ways, and the build fails on a difference.
"""
import chapter as CH
import draw
import lib
import rm
from tactics import FAMILY_ACCENT, MAIN, OTHER, band, bars, fmt, pct, stacked, swatches

ID = "T2"
SLUG = "tactic-areas"

W = 2400
G = 40
S = 13.5
# What the build expects tactics.json to say at MASULLO_COMMIT.
# directory (rm.chapter_of_module) -> its tactic steps
AREAS = {'AppA_AlgebraicNT': 15559,
 'AppB_AnalyticNT': 33964,
 'AppC_LCTVS': 21040,
 'AppD_SchwartzBruhat': 25050,
 'AppE_TopologicalStacks': 438,
 'Ch01_Introduction': 12801,
 'Ch02_AdelicTheta': 9479,
 'Ch03_IdelicZeta': 17056,
 'Ch04_PeriodicSchauderBases': 10500,
 'Ch05_ThetaZSpaces': 33145,
 'Ch06_LocalGlobal': 11203,
 'Ch07_SchauderBasesZeta': 37912,
 'Ch08_PeriodicOrbits': 2851,
 'Ch09_HardySobolev': 8981,
 'Ch10_TraceSpectral': 26791,
 'Ch11_ShellStructure': 14825,
 'Ch12_TraceGeometric': 9843,
 'Ch13_ZerosHecke': 2308,
 'Ch14_Complements': 1018,
 'Challenge': 7,
 'External': 26919,
 'ForMathlib': 31033,
 'Main': 0,
 'RiemannMasulloClassField': 37,
 'Statements': 0,
 'scripts': 0}
# the declarations with a tactic block by their steps: 1, 2 to 3, 4 to 7, and so on, the last 512 and more
HISTOGRAM = [1531, 2563, 3187, 4340, 4021, 2497, 755, 99, 9, 0]
# the three declarations with the most steps
LONGEST = ["RiemannMasullo.infiniteEigendistribution_eq_zero_of_gaussian_proof",
           "RiemannMasullo.sLocalOrbitalPhase_sub_false_field", "RiemannMasullo.hasSum_heckeAsymptoticResidue"]
# the declarations the rule names against deps.json's: in both; deps.json's that the rule names otherwise, by
# kind, and where the rule has them; the rule's that deps.json lacks, by reason (the last, those with no reason
# found, in number)
JOIN = {"deps": 22569, "counted": 22854, "both": 22487, "both_with_steps": 18905, "same_line": True,
        "deps_only": {"abbrev": 1, "def": 9, "theorem": 72},
        "deps_only_found": {"same_line": 79, "next_line": 3, "nowhere": []},
        "counted_only": {"not_read": {"Challenge": 7, "RiemannMasulloClassField": 4, "scripts": 17},
                         "no_name": 268, "dot": 42, "other": 29}}
# The directories drawn apart from the library's own: the code riemann-masullo vendors, and the files outside
# the library and its two root modules that deps.json does not read.
VENDORED = "External"
ROOTS = ("Statements", "Main")


def build():
    m = rm.load()
    tc = rm.read_tactics()
    t, areas, files = tc["totals"], tc["areas"], tc["files"]
    rm.require("T2 AREAS", AREAS, {k: v["steps"] for k, v in areas.items()}, "T2's band 2")
    rm.require("T2 HISTOGRAM", HISTOGRAM, [h["declarations"] for h in tc["histogram"]], "T2's band 4")
    longest = tc["longest"]
    rm.require("T2 LONGEST", LONGEST, [x["declaration"] for x in longest[:len(LONGEST)]], "T2's band 5")
    j = tc["join"]
    rm.require("T2 JOIN", JOIN, {**j, "counted_only": {**j["counted_only"], "other": len(j["counted_only"]["other"])}},
               "T2's band 6, and tools/tactics/README.md")
    if sorted(tc["families"]) != sorted(MAIN + [f for f in OTHER if f != "unclassified"]):
        raise ValueError(f"T2: the families are {sorted(tc['families'])}, the poster colours {MAIN + OTHER}")
    # what the poster's words about the join rest on
    if j["deps"] != len(m.decls) or j["both"] + sum(j["deps_only"].values()) != j["deps"]:
        raise ValueError(f"T2: the join counts {j['deps']} declarations of deps.json, which has {len(m.decls)}")
    read = {rm.chapter_of_module(d.module) for d in m.decls}
    if set(j["counted_only"]["not_read"]) & read or not set(areas) - set(j["counted_only"]["not_read"]) <= read:
        raise ValueError(f"T2: band 2 says deps.json reads every directory but {sorted(j['counted_only']['not_read'])}; "
                         f"it reads {sorted(read)}")
    steps, ntac = t["steps"], t["tactic_declarations"]
    chapters = sorted((k for k in areas if k in read and k != VENDORED and k not in ROOTS), key=rm.chapter_order)
    others = [k for k in areas if k not in chapters and k != VENDORED]
    library = {"files": 0, "declarations": 0, "with_by": 0, "steps": 0, "unclassified": 0}
    for k in chapters:
        for f in library:
            library[f] += areas[k][f]

    c = lib.Canvas(
        ID, "Where the tactic steps are: by directory, by file and by declaration",
        f"riemann-masullo at {rm.SHORT}: the {fmt(steps)} tactic steps of its Lean source, in the "
        f"{len(chapters)} directories of the library, the vendored code and the other files; the files and the "
        f"declarations with the most; and how long a tactic block runs. Counted from the text by a lexical rule. "
        f"Nothing was elaborated and no Lean was built.",
        W, rm.sources(m) + f" diagrams/src/tactics.json, counted from the text of every `.lean` file there by rule "
        f"{tc['rule']} of count-tactics.py (the proof-posters plugin of riemann-diagrams) and sorted by "
        f"tools/tactics/families.toml, sha256 {tc['families_sha256'][:12]}… (tools/tactics/README.md).",
        state=rm.state(m))
    x0, x1 = c.x0, c.x1
    ww = x1 - x0
    y = c.y
    y += draw.nav(c, ID, y)

    def mix(e):
        return {**e["families"], "unclassified": e["unclassified"]}

    def per(e):
        return fmt(e["steps"] // e["with_by"]) if e["with_by"] else "none"

    # ------------------------------------------------------------------------------------ 1 · reading the poster
    y = band(c, x0, y, "1 · Reading the poster")
    key = [
        "The count is " + draw.to_poster("T1", "T1") + "'s: a **step** is the word that opens a tactic step in the "
        "source text, and a **family** is this poster's grouping of those words. T1 says how a step is counted, "
        "what is not counted, and what the rule misreads.",
        "**A directory** is one of the Lean's, as on " + draw.to_poster("M4", "M4") + " and the chapter posters: "
        "`RiemannMasullo/Ch05_ThetaZSpaces/` and so on, with `ForMathlib`. The vendored code under "
        f"`RiemannMasullo/{VENDORED}/` is drawn apart, and so are the files outside the library.",
        "**A long tactic block is not a hard proof**, and a short one is not an easy one: one `simp` may close "
        "what forty steps spell out. The counts compare how the formalisation is written, part against part.",
    ]
    nums = [
        f"**{fmt(steps)} steps** in the {fmt(ntac)} declarations with a tactic block: "
        f"{fmt(steps // ntac)} each on average, rounded down.",
        f"**{fmt(library['steps'])} steps** ({pct(library['steps'], steps)}) are in the {len(chapters)} directories "
        f"of the library, and {fmt(areas[VENDORED]['steps'])} ({pct(areas[VENDORED]['steps'], steps)}) in the "
        f"vendored code.",
        f"**{fmt(sum(h['declarations'] for h in tc['histogram'] if h['from'] >= 64))} declarations** have 64 steps "
        f"or more; the longest has {fmt(longest[0]['steps'])}.",
    ]
    lw = (ww - G) * 0.6
    hk = max(c.card(0, 0, lw, "How to read the poster", key, draw=False, size=S),
             c.card(0, 0, ww - G - lw, "The steps in numbers", nums, draw=False, size=S))
    c.card(x0, y, lw, "How to read the poster", key, "grey", h=hk, size=S, tint=False)
    c.card(x0 + lw + G, y, ww - G - lw, "The steps in numbers", nums, "teal", h=hk, size=S, tint=False)
    y += hk + 46

    # ------------------------------------------------------------------------------------ 2 · the directories
    y = band(c, x0, y, "2 · The directories",
             "Each directory's files, declarations, declarations with a tactic block, and steps, with its share of "
             "all steps and its steps to a tactic block, rounded down. Then each one's steps by family, every bar "
             "the whole width. A chapter's name opens its poster.")
    acols = [("Directory", 520), ("Files", 110), ("Declarations", 170), ("With a tactic block", 220),
             ("Steps", 150), ("Of all steps", 150), ("Steps to a block", 180), ("No family holds", 190)]

    def name(k):
        lab = f"{rm.chapter_label(k)} · `{k}`" if rm.chapter_label(k) != k else f"`{k}`"
        return draw.to_poster(CH.poster_id(k), lab) if k in chapters else lab

    def arow(label, e, accent=None):
        cells = [label, fmt(e["files"]), fmt(e["declarations"]), fmt(e["with_by"]), fmt(e["steps"]),
                 pct(e["steps"], steps), per(e), fmt(e["unclassified"]) if e["unclassified"] else "none"]
        return {"cells": cells, "accent": accent} if accent else cells

    rows = [arow(name(k), areas[k]) for k in chapters]
    rows.append(arow(f"**The library's {len(chapters)} directories**", library, "grey"))
    rows.append(arow(f"Vendored · `{VENDORED}`", areas[VENDORED]))
    rows += [arow(f"`{k}`", areas[k]) for k in others]
    rows.append(arow("**Every file**", {"files": t["files"], "declarations": t["declarations"],
                                        "with_by": t["declarations_with_by"], "steps": steps,
                                        "unclassified": t["unclassified"]}, "grey"))
    y += c.table(x0, y, acols, rows, size=13) + 14
    y += c.para(x0, y, ww,
                f"`{VENDORED}` is code riemann-masullo vendors, under its own licences; the other posters count it "
                f"apart and draw none of it. `Statements.lean` and `Main.lean` have no tactic block: `Main.lean` "
                f"obtains each target from a theorem of the library. "
                + ", ".join(f"`{k}`" for k in j["counted_only"]["not_read"]) + " are not read by `deps.json`.",
                size=13.5, color="muted") + 20
    y += swatches(c, x0, y) + 12
    shown = chapters + [VENDORED]
    y += stacked(c, x0, y, ww, [(rm.chapter_label(k) if k != VENDORED else "Vendored", mix(areas[k]),
                                 f"{fmt(areas[k]['steps'])} steps") for k in shown], labelw=170, textw=170) + 46

    # ------------------------------------------------------------------------------------ 3 · the files
    fsteps = sum(f["steps"] for f in files)
    y = band(c, x0, y, f"3 · The {len(files)} files with the most steps",
             f"They hold {pct(fsteps, steps)} of all steps, in {len(files)} of the {fmt(t['files'])} files. Left: "
             "each file's steps, to scale, with its declarations that have a tactic block. Right: the same files' "
             "steps by family.")
    hw = (ww - G) / 2

    def short(f):
        return f["file"].removeprefix(rm.LIB + "/").removesuffix(".lean")

    bars(c, x0, y, hw, [(short(f), f["steps"], "grey", f"{fmt(f['steps'])} · {fmt(f['with_by'])} blocks")
                        for f in files], labelw=400, mono=True, textw=190)
    y += stacked(c, x0 + hw + G, y, hw, [(short(f), mix(f), f"{per(f)} to a block") for f in files], labelw=400,
                 mono=True, textw=150) + 46

    # ------------------------------------------------------------------------------------ 4 · the spread
    hist = tc["histogram"]
    y = band(c, x0, y, "4 · How many steps a tactic block runs to",
             f"The {fmt(ntac)} declarations with a tactic block, by their steps. Each row is twice the one above.")

    def label(i):
        lo = hist[i]["from"]
        if i == len(hist) - 1:
            return f"{lo} and more"
        hi = hist[i + 1]["from"] - 1
        return f"{lo}" if hi == lo else f"{lo} to {hi}"

    seen = 0
    hrows = []
    for i, h in enumerate(hist):
        seen += h["declarations"]
        hrows.append((label(i), h["declarations"], "teal",
                      f"{fmt(h['declarations'])} · {pct(h['declarations'], ntac)} · {pct(seen, ntac)} up to here"))
    y += bars(c, x0, y, ww * 0.62, hrows, labelw=150) + 46

    # ------------------------------------------------------------------------------------ 5 · the longest
    by_written = {(d.module, d.key.removeprefix("private ")): d for d in m.decls}
    y = band(c, x0, y, f"5 · The {len(longest)} declarations with the most steps",
             "A name opens its line at the pin; its item opens the card on its chapter poster. The families are the "
             "three with the most of the declaration's steps.")
    lrows = []
    for x in longest:
        d = by_written.get((x["module"], x["declaration"]))
        card = draw.item_line(c, d) if d is not None else []
        top = sorted(x["families"].items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        state = "" if d is None else ("open" if d.open else "rests on something open" if m.open_below(d.i) else "")
        lrows.append({"cells": [draw.to_url(rm.blob(x["file"], x["line"]), f"`{rm.display_name(x['declaration'])}`"),
                                f"`{x['file'].removeprefix(rm.LIB + '/')}:{x['line']}`", fmt(x["steps"]),
                                card[0][len("Item: "):] if card else "none",
                                " · ".join(f"{f} {fmt(n)}" for f, n in top), state],
                      "accent": "red" if state == "open" else "amber" if state else None})
    y += c.table(x0, y, [("Declaration", 600), ("File and line", 520), ("Steps", 90), ("Its item", 260),
                         ("Its steps, by family", 440), ("State in the Lean", 378)], lrows, size=12.5, hsize=12.5,
                 pad=7) + 46

    # ------------------------------------------------------------------------------------ 6 · against deps.json
    co, dof = j["counted_only"], j["deps_only_found"]
    n_only = sum(co["not_read"].values()) + co["no_name"] + co["dot"] + len(co["other"])
    y = band(c, x0, y, "6 · The declarations counted, against those of `deps.json`",
             "The rule that counts steps finds declarations in the text; `deps.json` holds the declarations of the "
             "compiled library. The two are matched by module and by name as written, so that a reader can tell "
             "how far the count and the other posters speak of the same declarations.")
    jw = ww * 0.5
    jrows = [
        ["Declarations the rule finds in the text", fmt(j["counted"])],
        ["Declarations of `deps.json`", fmt(j["deps"])],
        {"cells": ["**In both, by module and name**", f"**{fmt(j['both'])}**"], "accent": "teal"},
        ["… of them with a tactic step", fmt(j["both_with_steps"])],
        ["… of them on the same line in both", "all" if j["same_line"] else "not all"],
        {"cells": ["**In `deps.json` only**", f"**{fmt(sum(j['deps_only'].values()))}**"], "accent": "amber"},
        ["… by kind", ", ".join(f"{fmt(n)} {k}" for k, n in j["deps_only"].items())],
        ["… which the rule has on the same line, under another name", fmt(dof["same_line"])],
        ["… which the rule has with no name: the name is on the line after the keyword", fmt(dof["next_line"])],
        ["… which the rule does not have", fmt(len(dof["nowhere"])) if dof["nowhere"] else "none"],
        {"cells": ["**In the text only**", f"**{fmt(n_only)}**"], "accent": "amber"},
        ["… in a file `deps.json` does not read", ", ".join(f"{fmt(n)} in `{k}`" for k, n in co["not_read"].items())],
        ["… declared with no name (an instance)", fmt(co["no_name"])],
        ["… written `name.{u}`, which the rule reads as `name.`", fmt(co["dot"])],
        ["… named otherwise by the rule", fmt(len(co["other"]))],
    ]
    jh = c.table(x0, y, [("", jw - 360), ("Declarations", 360)], jrows, size=13, header=False)
    rx = x0 + jw + G
    vend = sum(1 for mod, _, _ in co["other"] if rm.chapter_of_module(mod) == VENDORED)
    said = [
        f"**{pct(j['both'], j['deps'])} of the declarations of `deps.json`** are found by the rule under the same "
        f"module and name, each on the same line. "
        + (f"The rule has the other {fmt(sum(j['deps_only'].values()))} too, under another name or none, so their "
           f"steps are in every total here." if not dof["nowhere"] else
           f"Of the other {fmt(sum(j['deps_only'].values()))}, the rule does not have {fmt(len(dof['nowhere']))}: "
           f"what steps they have are counted with another declaration, or not at all."),
        f"**The rule misnames {fmt(co['dot'] + len(co['other']))} declarations** of the modules `deps.json` reads: "
        f"{fmt(co['dot'])} written with a universe, and {fmt(len(co['other']))} whose namespace it builds "
        f"otherwise, {fmt(vend)} of them in the vendored code. Their names differ; their steps are in every total "
        f"here.",
        "**A declaration with no name** is an instance written without one. Lean names it from its type, and the "
        "rule, which reads text, cannot.",
        "This is a comparison of names. It does not check a count: no step was compared with what Lean elaborated.",
    ]
    sh = c.card(rx, y, x1 - rx, "What the comparison shows", said, "grey", size=S, tsize=14, tint=False)
    y += max(jh, sh) + 34
    c.para(x0, y, ww,
           "**What this does not say.** Nothing was built, elaborated or proved here. A count is of words in the "
           f"text at the pin, by rule {tc['rule']} of count-tactics.py, and says where the formalisation's tactic "
           "steps are written: not how hard a part is, how much work it took, or that it is right. A family is "
           "this poster's grouping. The directories are the Lean's; the manuscript is not read.",
           size=13.5, color="muted")
    return c
