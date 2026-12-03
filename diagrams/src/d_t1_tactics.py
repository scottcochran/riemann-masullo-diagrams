"""T1: how the formalisation is written. The tactic steps of riemann-masullo's Lean source, by family and by word.

Reads diagrams/src/tactics.json (rm.read_tactics), written outside the build by tools/tactics/build-tactics.py from
the text of every `.lean` file at MASULLO_COMMIT, with the proof-posters plugin's count-tactics.py: the words that
open tactic steps, sorted into the families of tools/tactics/families.toml. Nothing was elaborated, so a count is of
words as written. Laid out as the families, each family's words, the words used most, the steps that close a goal
with no checked proof or ask the editor for one, and what no family holds.

Every value below is compared with the file, both ways, and the build fails on a difference. Band 5's reading of the
`sorry` steps is compared with deps.json and comparator.json.
"""
import draw
import lib
import rm
from tactics import FAMILY_ACCENT, band, bars, fmt, pct

ID = "T1"
SLUG = "tactics"

W = 2400
G = 40
S = 13.5
# What the build expects tactics.json to say at MASULLO_COMMIT. Set each to what the file now says, and re-read
# the band it stands behind.
TOTALS = {"files": 684, "declarations": 22854, "declarations_with_by": 19002, "tactic_declarations": 19002,
          "steps": 352760, "classified": 351809, "unclassified": 951, "unclassified_words": 105, "sorry_tokens": 14}
# the steps of each family, in order
COUNTS = {"structure": 217932, "rewriting": 58733, "simp": 27331, "order": 15332, "algebra": 12894, "logic": 6714,
          "analysis": 3851, "search": 3837, "casts": 3441, "combinators": 1730, "trust": 14, "left-in": 0}
# the twelve words with the most steps, in order
TOP = ["have", "rw", "let", "exact", "simp", "refine", "obtain", "change", "intro", "apply", "simpa", "norm_num"]
# every step of the families trust and left-in: (file, declaration, word)
FINDINGS = [
    ("Challenge.lean", "riemannHypothesis", "sorry"),
    ("Challenge.lean", "riemannZeta_eq_zero_re", "sorry"),
    ("Challenge.lean", "LFunction_ne_zero_of_half_lt_re", "sorry"),
    ("Challenge.lean", "LFunction_eq_zero_re", "sorry"),
    ("Challenge.lean", "LFunction_eq_zero_re_of_isPrimitive", "sorry"),
    ("Challenge.lean", "dedekindZeta_zeros_re", "sorry"),
    ("Challenge.lean", "heckeLFunction_zeros_re", "sorry"),
    ("RiemannMasullo/Ch07_SchauderBasesZeta/Sec3b.lean",
     "RiemannMasullo.sLocalPWOrbital_bases_bounded_interpolation_laurent_other_prime_shift_minima", "sorry"),
    ("RiemannMasullo/Ch10_TraceSpectral/Sec2.lean",
     "RiemannMasullo.spectralStripJet_order_and_margin_multiplicity_bounded", "sorry"),
    ("RiemannMasullo/Ch10_TraceSpectral/Sec2.lean",
     "RiemannMasullo.spectralStripJet_multiple_zero_bounded_height_representatives", "sorry"),
    ("RiemannMasullo/Ch10_TraceSpectral/Sec2.lean", "RiemannMasullo.spectralStripJet_multiple_real_zeros_finite",
     "sorry"),
    ("RiemannMasullo/Ch10_TraceSpectral/Sec3.lean",
     "RiemannMasullo.spectralStripConvolution_traceCauchy_compact_block_series", "sorry"),
    ("RiemannMasullo/Ch10_TraceSpectral/Sec4b_Isolated.lean",
     "RiemannMasullo.Isolated.spectralStripGeometricKernel_blocks_bddAbove", "sorry"),
    ("RiemannMasullo/Ch12_TraceGeometric/Sec5.lean", "RiemannMasullo.traceFormula_exteriorZeros", "sorry"),
]
# the words no family holds with the most steps, in order: read by a person at every move of the pin, since they
# are the tactics tools/tactics/families.toml lacks and the words the rule misreads as steps
UNCLASSIFIED = ["lit", "map_mul'", "map_smul'", "n", "finiteLocalEulerFactor", "map_add'", "open", "B", "A",
                "finitePlacePrincipalValue", "heckePrimePowerLogTerm", "ideleClassNormTwist"]
TOP_N = 30
CHALLENGE = "Challenge.lean"


def written(d):
    """A declaration of deps.json as the rule names it: its module, and its name without a private prefix."""
    return d.module, d.key.removeprefix("private ")


def build():
    m = rm.load()
    tc = rm.read_tactics()
    t, fams = tc["totals"], tc["families"]
    rm.require("T1 TOTALS", TOTALS, t, "tools/tactics/meta.json against the previous one, and T1's band 1")
    counts = {k: v["steps"] for k, v in fams.items()}
    rm.require("T1 COUNTS", list(COUNTS.items()), list(counts.items()), "T1's bands 2 and 3")
    words = sorted(((w, f, v) for f, e in fams.items() for w, v in e["words"].items()),
                   key=lambda x: (-x[2]["steps"], x[0]))
    rm.require("T1 TOP", TOP, [w for w, _, _ in words[:len(TOP)]], "T1's band 4")
    found = [(x["file"], x["declaration"], x["word"]) for x in tc["findings"]]
    rm.require("T1 FINDINGS", FINDINGS, found, "T1's band 5, every row and the card beside them")
    rm.require("T1 UNCLASSIFIED", UNCLASSIFIED, [x["word"] for x in tc["unclassified"][:len(UNCLASSIFIED)]],
               "the words no family holds, from the top: add a tactic to tools/tactics/families.toml and rebuild "
               "tactics.json, leave a misreading; then T1's band 6")
    if sorted(set(FAMILY_ACCENT) - {"unclassified"}) != sorted(fams):
        raise ValueError(f"T1: the families are {sorted(fams)}, the poster colours {sorted(FAMILY_ACCENT)}")
    # Band 5's reading, checked: every trust step is a `sorry`; the ones in Challenge.lean are the targets of
    # comparator.json; the others are, declaration for declaration, the open declarations of deps.json; and the
    # token occurs nowhere else.
    trust = [x for x in tc["findings"] if x["family"] == "trust"]
    left = [x for x in tc["findings"] if x["family"] == "left-in"]
    posed = [x for x in trust if x["file"] == CHALLENGE]
    lib_trust = [x for x in trust if x["file"] != CHALLENGE]
    by_written = {written(d): d for d in m.decls}
    if {x["word"] for x in trust} - {"sorry"} or t["sorry_tokens"] != sum(x["steps"] for x in trust):
        raise ValueError(f"T1: band 5 says every trust step is a `sorry` and the token occurs nowhere else; the "
                         f"words are {sorted({x['word'] for x in trust})} and the token occurs {t['sorry_tokens']} "
                         f"times")
    if sorted(x["declaration"] for x in posed) != sorted(m.target_names):
        raise ValueError(f"T1: band 5 says the `sorry` steps of {CHALLENGE} are the targets of comparator.json; "
                         f"they are in {[x['declaration'] for x in posed]}")
    if sorted((x["module"], x["declaration"]) for x in lib_trust) != sorted(written(d) for d in m.opens):
        raise ValueError(f"T1: band 5 says the `sorry` steps of the library are the open declarations of deps.json; "
                         f"the steps are in {[x['declaration'] for x in lib_trust]}, the open declarations are "
                         f"{[d.key for d in m.opens]}")
    steps, ntac = t["steps"], t["tactic_declarations"]
    meta = tc["meta"]

    c = lib.Canvas(
        ID, "How the formalisation is written: its tactic steps, by family and by word",
        f"riemann-masullo at {rm.SHORT}: the {fmt(t['files'])} `.lean` files of the repository hold "
        f"{fmt(t['declarations'])} declarations, {fmt(t['declarations_with_by'])} of them with a tactic block, and "
        f"{fmt(steps)} tactic steps. Counted from the text of the source by a lexical rule. Nothing was elaborated "
        f"and no Lean was built.",
        W, rm.sources(m) + f" diagrams/src/tactics.json, counted from the text of every `.lean` file there by rule "
        f"{tc['rule']} of count-tactics.py (the proof-posters plugin of riemann-diagrams) and sorted by "
        f"tools/tactics/families.toml, sha256 {tc['families_sha256'][:12]}… (tools/tactics/README.md).",
        state=rm.state(m))
    x0, x1 = c.x0, c.x1
    ww = x1 - x0
    y = c.y
    y += draw.nav(c, ID, y)

    # ------------------------------------------------------------------------------------ 1 · reading the poster
    y = band(c, x0, y, "1 · Reading the poster")
    key = [
        "A Lean proof is written as tactics and checked as a term. The term is what the kernel sees, and what the "
        "other posters read through `deps.json`; the tactics are only in the source. This poster reads them there.",
        "**A step** is the word that opens it, as written: `simp`, `rw`, `exact`. It is counted where the text "
        "starts one: after `by`, on a new line at the column of its block, after `;`, `<;>` or a bullet, and after "
        "a combinator such as `try`. A line indented further continues the step above. So `nlinarith [h1, h2]` is "
        "one step whatever it searches, and `simp` is one step whether it closes one goal or forty.",
        "**Not counted**: a proof written as a term, with no `by`; a tactic run inside another (the `simp` that "
        "`field_simp` calls); what a macro expands to. **Miscounted**: a term after `=>` in a term-mode `match`, and "
        "a structure field written with arguments after a tactic block, are read as steps, and land in band 6. "
        "The docstring of count-tactics.py states the rule and each such case.",
        "**A family** groups words by the kind of move: `ring` and `field_simp` normalise an identity, `linarith` "
        "and `positivity` prove an inequality. The families and the sentence under each are a grouping, the "
        "plugin's with 30 words added here (`tools/tactics/families.toml`), and not Lean's. Where a tactic comes "
        "from (Lean, Mathlib or this project) is not shown: the count does not read it.",
    ]
    ext = tc["areas"]["External"]
    nums = [
        f"**{fmt(t['declarations'])} declarations** in {fmt(t['files'])} files; "
        f"**{fmt(t['declarations_with_by'])}** ({pct(t['declarations_with_by'], t['declarations'])}) have a tactic "
        f"block. The others are definitions, structures, and proofs written as terms.",
        f"**{fmt(steps)} steps**, {fmt(t['classified'])} in a family ({pct(t['classified'], steps)}); "
        f"{fmt(t['unclassified'])} under {fmt(t['unclassified_words'])} words that no family holds.",
        f"**{fmt(steps // ntac)} steps** to a declaration with a tactic block, on average, rounded down. "
        + draw.to_poster("T2", "T2") + " gives the spread, and where in the tree the steps are.",
        f"**The whole repository is counted**, used by the target theorems or not: the library, `Statements.lean`, "
        f"`Main.lean`, `Challenge.lean`, the scripts, and the code riemann-masullo vendors under "
        f"`RiemannMasullo/External/`, which holds {fmt(ext['steps'])} of the steps ({pct(ext['steps'], steps)}) and "
        f"which the other posters count apart.",
    ]
    lw = (ww - G) * 0.6
    hk = max(c.card(0, 0, lw, "How to read the poster", key, draw=False, size=S),
             c.card(0, 0, ww - G - lw, "The source in numbers", nums, draw=False, size=S))
    c.card(x0, y, lw, "How to read the poster", key, "grey", h=hk, size=S, tint=False)
    c.card(x0 + lw + G, y, ww - G - lw, "The source in numbers", nums, "teal", h=hk, size=S, tint=False)
    y += hk + 46

    # ------------------------------------------------------------------------------------ 2 · the families
    top3 = list(fams)[:3]
    y = band(c, x0, y, f"2 · The {rm_number(len(fams))} families",
             "Each family's steps, to scale, with its share of all steps and the share of the declarations with a "
             f"tactic block that hold at least one of its steps. The first three, {top3[0]}, {top3[1]} and "
             f"{top3[2]}, hold {pct(sum(fams[f]['steps'] for f in top3), steps)} of the steps.")
    y += bars(c, x0, y, ww, [(f, e["steps"], FAMILY_ACCENT[f],
                              f"{fmt(e['steps'])} steps · {pct(e['steps'], steps)} · in "
                              f"{pct(e['declarations'], ntac)} of declarations") for f, e in fams.items()],
              labelw=170, rowh=32, textw=420) + 46

    # ------------------------------------------------------------------------------------ 3 · each family's words
    y = band(c, x0, y, "3 · Each family's words",
             "Every word of the family that the source uses, with its steps, and the family's words it never uses. "
             "The first sentence of each card is the grouping's description of the family.")
    order = list(fams)
    for r in range(0, len(order), 4):
        row = order[r:r + 4]
        cw = (ww - 3 * G) / 4
        bodies = []
        for f in row:
            e = fams[f]
            body = [f"**The grouping says** it {e['say']}."]
            if e["words"]:
                body.append(" · ".join(f"`{w}` {fmt(v['steps'])}" for w, v in e["words"].items()))
            body.append(("**Never used:** " + ", ".join(f"`{w}`" for w in e["never"])) if e["never"]
                        else "**Every word of the family is used.**")
            bodies.append(body)
        h = max(c.card(0, 0, cw, f, b, draw=False, size=S) for f, b in zip(row, bodies))
        for i, (f, b) in enumerate(zip(row, bodies)):
            acc = FAMILY_ACCENT[f] if FAMILY_ACCENT[f] != "faint" else "grey"
            c.card(x0 + i * (cw + G), y, cw, f"{f} · {fmt(fams[f]['steps'])} steps", b, acc, h=h, size=S, tint=False)
        y += h + 24
    y += 22

    # ------------------------------------------------------------------------------------ 4 · the words used most
    y = band(c, x0, y, f"4 · The {TOP_N} words used most",
             f"They hold {pct(sum(v['steps'] for _, _, v in words[:TOP_N]), steps)} of all steps. The bar is the "
             "word's steps, in its family's colour, both columns to the scale of the first word; then its share of "
             "all steps, its family, and the share of the declarations with a tactic block that use it at least "
             "once.")
    half = TOP_N // 2
    hw = (ww - G) / 2
    for i in range(2):
        part = words[i * half:(i + 1) * half]
        bars(c, x0 + i * (hw + G), y, hw,
             [(w, v["steps"], FAMILY_ACCENT[f],
               f"{fmt(v['steps'])} · {pct(v['steps'], steps)} · {f} · in {pct(v['declarations'], ntac)}")
              for w, f, v in part], labelw=150, mono=True, top=words[0][2]["steps"], textw=350)
    y += half * 30 + 46

    # ------------------------------------------------------------------------------------ 5 · trust and left-in
    y = band(c, x0, y, "5 · Steps that close a goal unchecked, and searches left in",
             "Two families are findings and not styles. **trust**: `sorry`, `admit` and `native_decide` close a "
             "goal without a proof the kernel checks. **left-in**: `exact?`, `simp?` and the like ask the editor "
             "for a proof, and are normally replaced by its answer.")
    tw = ww * 0.6
    frows = []
    for x in trust + left:
        d = by_written.get((x["module"], x["declaration"]))
        where = (draw.to_poster("M2", "M2", anchor=draw.m2_target(m, d)) if d is not None and d.open else
                 "a target, restated" if x["file"] == CHALLENGE else "")
        frows.append({"cells": [x["word"], draw.to_url(rm.blob(x["file"], x["line"]),
                                                       f"`{rm.display_name(x['declaration'])}`"),
                                f"`{x['file'].removeprefix(rm.LIB + '/')}:{x['line']}`", where],
                      "accent": "red" if d is not None and d.open else None})
    fh = c.table(x0, y, [("Word", 90, {"mono": True}), ("Declaration", tw - 90 - 400 - 190), ("File and line", 400),
                         ("Where it is drawn", 190)], frows, size=12.5, hsize=12.5, pad=7, accent="red")
    rx = x0 + tw + G
    never_trust = [w for w in fams["trust"]["never"]]
    said = [
        f"**{len(trust)} trust steps, all `sorry`.** {len(posed)} are in `{CHALLENGE}`, which restates the "
        f"{len(m.targets)} targets of comparator.json with `sorry` for their proofs: it poses what `Main.lean` "
        f"answers, and nothing imports it. The other {len(lib_trust)} are in the library."
        + (f" Never written: {', '.join(f'`{w}`' for w in never_trust)}." if never_trust else ""),
        f"**The {len(lib_trust)} in the library are the {len(m.opens)} open declarations of `deps.json`**, "
        f"declaration for declaration: the ones whose terms name `sorryAx`, which "
        + draw.to_poster("M2", "M2") + " draws and of which " + draw.to_poster("M1", "M1", anchor="floor")
        + f" shows the one under the targets. The token `sorry` occurs {t['sorry_tokens']} times in the source "
        f"outside comments and strings: these steps, and nowhere else.",
        ("**No left-in step.** Never written: " + ", ".join(f"`{w}`" for w in fams["left-in"]["never"]) + ".")
        if not left else f"**{len(left)} left-in steps**, listed on the left.",
        f"**The check that counts** is not this one. A word in the text is a hint; what a term rests on is the "
        f"fact, and `deps.json` holds it for `sorryAx` only. comparator.json permits the axioms "
        + ", ".join(f"`{a}`" for a in m.axioms) + ". Which axioms each term uses was not read here.",
    ]
    sh = c.card(rx, y, x1 - rx, "Interpretation (this poster's own)", said, "amber", size=S, tsize=14, tint=False)
    y += max(fh, sh) + 46

    # ------------------------------------------------------------------------------------ 6 · unclassified
    rest = tc["unclassified_rest"]
    un = tc["unclassified"]
    y = band(c, x0, y, "6 · What no family holds, and the attributes",
             f"Left: the {len(un)} words with the most steps that no family holds, of "
             f"{fmt(t['unclassified_words'])}; together the {fmt(t['unclassified_words'])} hold "
             f"{fmt(t['unclassified'])} steps, {pct(t['unclassified'], steps)} of all. At this pin they are words "
             "the rule misreads as steps, and a few tactics left out of the grouping, `open … in` among them: "
             "`lit` is a function applied after `=>` in the arms of a term-mode `match` in vendored code, and "
             "`map_mul'` a structure's field. Each word opens the first declaration that has it. Right: the "
             "attributes written, counted where the text writes `@[…]` or `attribute […]`.")
    uw = ww * 0.74
    third = (len(un) + 2) // 3
    cw3 = (uw - 2 * 20) / 3
    uh = 0
    for i in range(3):
        part = un[i * third:(i + 1) * third]
        rows = [[draw.to_url(rm.blob(x["file"], x["line"]), f"`{x['word']}`"), fmt(x["steps"]),
                 fmt(x["declarations"])] for x in part]
        if i == 2:
            rows.append([f"… {fmt(rest['words'])} more", fmt(rest["steps"]), ""])
        uh = max(uh, c.table(x0 + i * (cw3 + 20), y, [("Word", cw3 - 70 - 110), ("Steps", 70),
                                                      ("Declarations", 110)], rows, size=12.5, hsize=12.5, pad=7))
    ax = x0 + uw + G
    aw = x1 - ax
    arows = [[x["attribute"], fmt(x["uses"])] for x in tc["attributes"]]
    if tc["attributes_rest"]:
        arows.append([f"… {tc['attributes_rest']} more", ""])
    ah = c.table(ax, y, [("Attribute", aw - 170, {"mono": True}), ("Times written", 170)], arows, size=12.5,
                 hsize=12.5, pad=7)
    y += max(uh, ah) + 34
    c.para(x0, y, ww,
           "**What this does not say.** Nothing was built, elaborated or proved here. A count is of words in the "
           f"text at the pin, by rule {tc['rule']} of count-tactics.py (sha256 {meta['script_sha256'][:12]}…), and "
           "says how the formalisation is written: not what a tactic did, how hard a step is, or that a proof is "
           "right. A family is this poster's grouping. The tactics are the Lean's; the manuscript is not read.",
           size=13.5, color="muted")
    return c


def rm_number(n):
    """12 -> 'twelve', for a heading."""
    return next((w for w, k in rm.WORDS.items() if k == n), str(n))
