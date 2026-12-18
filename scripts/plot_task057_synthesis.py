"""TASK-009 synthesis figures for TASK-051 and TASK-057 (ADR-072-080), as dependency-free SVG.

  # 1) numbers (needs the local rows under <R>/.local; writes the data table that is committed)
  python scripts/plot_task057_synthesis.py data --local-root <R>
  # 2) figures from the committed data table only
  python scripts/plot_task057_synthesis.py figures

All numbers come from committed reports (reports/synthetic/*.json) or from the local per-episode
rows of the frozen runs; nothing is simulated. Synthetic fires only; no FEDS, VALIDATION or TEST
2024 data. Palette: the validated reference categorical slots 1-3 and the blue/red diverging pair.
"""
import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
SYN = ROOT / "reports" / "synthetic"
FIG = ROOT / "reports" / "figures"
DATA = FIG / "task057-synthesis-data.json"

# ---------------------------------------------------------------- numbers

def _seed_fire_matrix(agent_rows, rule_rows, label, budget, seeds):
    import numpy as np
    from wildfire_rl import budget_learning as bl
    ref = bl.per_fire([r for r in rule_rows if r["policy"] == "downwind" and r["budget"] == budget])
    fires = sorted(ref)
    m = np.zeros((len(seeds), len(fires)))
    for i, s in enumerate(seeds):
        pf = bl.per_fire([r for r in agent_rows if r["policy"] == label and r["budget"] == budget
                          and r["seed"] == s])
        m[i] = [pf[f] - ref[f] for f in fires]
    return m, fires, ref


def _summary(m):
    from wildfire_rl import budget_learning as bl
    fm = m.mean(axis=0)
    lo, hi = bl.two_level_bootstrap(m, n=10_000, seed=0)
    d = bl.describe(fm)
    return dict(mean=float(fm.mean()), ci95=[lo, hi], median=d["median"], better=d["positive"],
                worse=d["negative"], equal=d["zero"], fires=int(m.shape[1]),
                seeds=[float(x) for x in m.mean(axis=1)])


def compute(local_root):
    import numpy as np
    local = Path(local_root) / ".local"
    seeds = list(range(10))
    run3 = json.loads((local / "task-051" / "run-3" / "rows.json").read_text(encoding="utf-8"))
    t2 = json.loads((local / "task-057" / "run-1" / "rows-B.json").read_text(encoding="utf-8"))
    groups = {
        "v3": (run3["agents"], run3["rules"]["eval"], "base", "v3 agent sam, test 1 (56 ocijenjenih požara, ADR-077)"),
        "A": (t2["agents"], t2["rules"], "A", "hibrid A, T2 (187 požara, ADR-080)"),
        "B": (t2["agents"], t2["rules"], "B", "dotrening B, T2 (187 požara, ADR-080)"),
    }
    tests = {}
    loss = {}
    for key, (agents, rules, label, title) in groups.items():
        tests[key] = dict(title=title, budgets={})
        for b in (1, 2, 4):
            m, fires, ref = _seed_fire_matrix(agents, rules, label, b, seeds)
            tests[key]["budgets"][str(b)] = _summary(m)
            if b == 2 and key in ("v3", "A"):
                fm = m.mean(axis=0)
                loss[key] = [[float(ref[f]), float(d)] for f, d in zip(fires, fm)]
    journey = []
    for name, report, set_name in (
            ("v1\nručne ekipe", "task-051-learncheck-v1", "train"),
            ("podešavanje\nK1–K3", "task-051-tuning-v1", "train"),
            ("v2\nbuldožeri", "task-051-learncheck-v2", "train"),
            ("v3\nduže učenje", "task-051-learncheck-v3", "train")):
        rep = json.loads((SYN / (report + ".json")).read_text(encoding="utf-8"))
        vals = [float(v["minus_downwind"]) for v in rep["seeds"].values()]
        journey.append(dict(step=name, set=set_name, seeds=vals, mean=float(np.mean(vals)),
                            source="reports/synthetic/%s.json" % report))
    for key, name in (("v3", "v3 sam\ntest 1"), ("A", "hibrid A\nT2"), ("B", "dotrening B\nT2")):
        t = tests[key]["budgets"]["2"]
        journey.append(dict(step=name, set="test", seeds=t["seeds"], mean=t["mean"],
                            ci95=t["ci95"], source=tests[key]["title"]))
    bl_rep = json.loads((SYN / "task-051-budget-learning-v1.json").read_text(encoding="utf-8"))
    finetune = []
    for key, name in (("C2_ft_minus_base_B1", "ft1 − osnova, B=1"),
                      ("C2_ft_minus_base_B4", "ft4 − osnova, B=4"),
                      ("C2k_ft_minus_control_B1", "ft1 − kontrola, B=1"),
                      ("C2k_ft_minus_control_B4", "ft4 − kontrola, B=4")):
        r = bl_rep["analysis"]["primary_tests"][key]
        finetune.append(dict(test=name, mean=r["mean"], ci95=r["ci95"], p_holm=r["p_holm"]))
    sig = json.loads((SYN / "task-051-signal-check-v1.json").read_text(encoding="utf-8"))
    signal = []
    for s in ("S0", "S1", "S2"):
        for dec, key in (("prva (0 h)", "U2_first_decision"), ("druga (12 h)", "U2_second_decision")):
            for method in ("knn", "ridge"):
                r = sig[s][key][method]
                signal.append(dict(setting=s, decision=dec, method=method, gain=r["gain"],
                                   ci95=r["ci95"]))
    out = dict(
        note="All values are saved-fraction differences (fraction, not pp) against `downwind` unless "
             "named otherwise. Synthetic fires only. Generated by scripts/plot_task057_synthesis.py data.",
        journey=journey, tests=tests, finetune=finetune, signal=signal, loss_scatter_B2=loss)
    FIG.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("data:", DATA)


# ---------------------------------------------------------------- SVG

INK, INK2, GRID, ZERO = "#191919", "#666666", "#e6e6e6", "#8c8c8c"
S1, S2, S3 = "#257de0", "#f47230", "#00b894"  # categorical slots 1-3 (validated, light)
GOOD, BAD, MID = "#2370cd", "#ec4647", "#c9c9c9"  # diverging poles and gray midpoint
FONT = "font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h = w, h
        self.parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                      'role="img" aria-label="%s"><title>%s</title>' % (w, h, w, h, escape(title), escape(title)),
                      '<rect width="100%%" height="100%%" fill="#ffffff"/>']

    def text(self, x, y, s, size=13, color=INK, anchor="start", weight="normal", italic=False):
        lines = str(s).split("\n")
        for i, line in enumerate(lines):
            self.parts.append('<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s" '
                              'font-weight="%s"%s style="%s">%s</text>' % (
                                  x, y + i * (size + 3), size, color, anchor, weight,
                                  ' font-style="italic"' if italic else "", FONT, escape(line)))

    def line(self, x1, y1, x2, y2, color=INK2, width=1, dash=None, cap="butt"):
        self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s '
                          'stroke-linecap="%s"/>' % (x1, y1, x2, y2, color, width,
                                                     ' stroke-dasharray="%s"' % dash if dash else "", cap))

    def circle(self, x, y, r, fill, ring="#ffffff", opacity=1.0, tip=None):
        t = "<title>%s</title>" % escape(tip) if tip else ""
        self.parts.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f" stroke="%s" '
                          'stroke-width="2">%s</circle>' % (x, y, r, fill, opacity, ring, t))

    def rect(self, x, y, w, h, fill, rx=0, tip=None, opacity=1.0):
        t = "<title>%s</title>" % escape(tip) if tip else ""
        self.parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" '
                          'fill-opacity="%.2f">%s</rect>' % (x, y, max(w, 0), max(h, 0), rx, fill, opacity, t))

    def save(self, path):
        Path(path).write_text("\n".join(self.parts + ["</svg>"]) + "\n", encoding="utf-8")


def pp(x):
    return "%+.2f pp" % (100 * x)


def yaxis(svg, x0, x1, ymap, lo, hi, step, fmt="%+g"):
    v = lo
    while v <= hi + 1e-9:
        y = ymap(v)
        svg.line(x0, y, x1, y, GRID if abs(v) > 1e-9 else ZERO, 1 if abs(v) > 1e-9 else 1.5)
        svg.text(x0 - 8, y + 4, (fmt % v) if abs(v) > 1e-9 else "0", 12, INK2, "end")
        v += step


def legend(svg, x, y, items):
    for label, color in items:
        svg.circle(x + 6, y - 4, 6, color, ring=color)
        svg.text(x + 18, y, label, 13, INK)
        x += 44 + 7.5 * len(label)


# Plain-language display names (the data file keeps the internal step and test names).
STEP_LABEL = {"v1\nručne ekipe": "ručne\nekipe", "podešavanje\nK1–K3": "podešene\npostavke",
              "v2\nbuldožeri": "buldožeri", "v3\nduže učenje": "buldožeri,\nduže učenje",
              "v3 sam\ntest 1": "samo RL\n(56 novih)", "hibrid A\nT2": "hibrid\n(187 novih)",
              "dotrening B\nT2": "hibrid + trening\n(187 novih)"}
FT_LABEL = {"ft1 − osnova, B=1": "B=1: naspram početnog agenta",
            "ft4 − osnova, B=4": "B=4: naspram početnog agenta",
            "ft1 − kontrola, B=1": "B=1: naspram istog treninga na B=2",
            "ft4 − kontrola, B=4": "B=4: naspram istog treninga na B=2"}


def fig_journey(d, path):
    svg = Svg(900, 520, "Put projekta: razlika prema pravilu niz vjetar na B=2")
    svg.text(24, 30, "Od prvog pokušaja do hibrida: razlika prema pravilu „niz vjetar“ (B=2, pp)", 18, INK, weight="bold")
    svg.text(24, 52, "Tačka = jedan nezavisno treniran agent; crtica = prosjek. Lijevo: požari na kojima je agent "
                     "učio; desno: novi požari.", 13, INK2)
    x0, x1, top, bot = 80, 880, 90, 430
    lo, hi = -5.0, 2.5
    ymap = lambda v: top + (hi - v) / (hi - lo) * (bot - top)  # noqa: E731
    yaxis(svg, x0, x1, ymap, lo, hi, 1.0, "%+.0f")
    steps = d["journey"]
    n = len(steps)
    col = (x1 - x0) / n
    ntrain = sum(1 for s in steps if s["set"] == "train")
    svg.rect(x0 + ntrain * col, top - 10, (n - ntrain) * col, bot - top + 10, "#f4f4f4")
    yaxis(svg, x0, x1, ymap, lo, hi, 1.0, "%+.0f")
    svg.text(x0 + ntrain * col / 2, top - 16, "požari na kojima je učio", 12, INK2, "middle")
    svg.text(x0 + ntrain * col + (n - ntrain) * col / 2, top - 16, "novi požari (pravi test)", 12, INK2, "middle")
    svg.line(x0 + ntrain * col, ymap(1.0), x1, ymap(1.0), INK2, 1, "5 4")
    svg.text(x0 + ntrain * col - 6, ymap(1.0) + 4, "prag 1 pp", 12, INK2, "end")
    svg.text(x0 + 4, ymap(0) - 6, "= kao pravilo niz vjetar", 12, INK2)
    for i, s in enumerate(steps):
        cx = x0 + (i + 0.5) * col
        for j, v in enumerate(s["seeds"]):
            off = (j - (len(s["seeds"]) - 1) / 2) * 5
            svg.circle(cx + off, ymap(100 * v), 4.5, S1, opacity=0.55,
                       tip="%s, agent %d: %s" % (s["step"].replace("\n", " "), j, pp(v)))
        if "ci95" in s:
            svg.line(cx, ymap(100 * s["ci95"][0]), cx, ymap(100 * s["ci95"][1]), INK, 1.5)
        svg.line(cx - 18, ymap(100 * s["mean"]), cx + 18, ymap(100 * s["mean"]), INK, 3, cap="round")
        svg.text(cx + 30, ymap(100 * s["mean"]) + 4, "%+.2f" % (100 * s["mean"]), 12, INK, "start", "bold")
        svg.text(cx, bot + 22, STEP_LABEL.get(s["step"], s["step"]), 12, INK, "middle")
    svg.text(24, 505, "RL = agent treniran pojačanim učenjem; hibrid = prvu jedinicu šalje pravilo, ostale RL agent. "
                      "Vertikalna crta = 95% interval.", 12, INK2)
    svg.save(path)


def fig_tests(d, path):
    svg = Svg(900, 460, "Novi požari: razlika prema pravilu niz vjetar po budžetu, s 95% intervalom")
    svg.text(24, 30, "Novi požari: razlika prema pravilu „niz vjetar“ po budžetu B (pp)", 18, INK, weight="bold")
    svg.text(24, 52, "Nijedna razlika ne prelazi preregistrovani prag (prosjek ≥ 1 pp i donja granica > 0).",
             13, INK2)
    x0, x1, top, bot = 80, 880, 110, 380
    lo, hi = -5.0, 3.0
    ymap = lambda v: top + (hi - v) / (hi - lo) * (bot - top)  # noqa: E731
    yaxis(svg, x0, x1, ymap, lo, hi, 1.0, "%+.0f")
    svg.line(x0, ymap(1.0), x1, ymap(1.0), INK2, 1, "5 4")
    svg.text(x1 - 4, ymap(1.0) - 6, "prag 1 pp", 12, INK2, "end")
    series = [("v3", S1, "samo RL agent (56 požara)"), ("A", S2, "hibrid (187 požara)"),
              ("B", S3, "hibrid + trening (187 požara)")]
    legend(svg, 80, 84, [(lab, c) for _, c, lab in series])
    col = (x1 - x0) / 3
    for k, b in enumerate(("1", "2", "4")):
        cx = x0 + (k + 0.5) * col
        svg.text(cx, bot + 24, "B = %s" % b, 14, INK, "middle", "bold")
        for j, (key, color, label) in enumerate(series):
            t = d["tests"][key]["budgets"][b]
            x = cx + (j - 1) * 60
            svg.line(x, ymap(100 * t["ci95"][0]), x, ymap(100 * t["ci95"][1]), color, 2.5, cap="round")
            svg.circle(x, ymap(100 * t["mean"]), 7, color,
                       tip="%s, B=%s: %s [%s; %s], bolji/lošiji %d/%d" % (
                           label, b, pp(t["mean"]), pp(t["ci95"][0]), pp(t["ci95"][1]),
                           t["better"], t["worse"]))
            txt = "%+.2f" % (100 * t["mean"])
            svg.text(x, ymap(100 * t["ci95"][0]) + 16, txt, 12, INK, "middle")
    svg.text(x0 + col / 2, bot + 44, "jedna jedinica: hibrid = pravilo", 12, INK2, "middle", italic=True)
    svg.text(24, 445, "B = broj jedinica (budžet). RL agent i hibridi su testirani na različitim novim požarima.", 12, INK2)
    svg.save(path)


def fig_wins(d, path):
    rows = []
    for key, name in (("v3", "samo RL agent (56)"), ("A", "hibrid (187)"), ("B", "hibrid + trening (187)")):
        for b in ("2", "4"):
            t = d["tests"][key]["budgets"][b]
            rows.append(("%s, B=%s" % (name, b), t))
    svg = Svg(900, 120 + 44 * len(rows), "Broj požara gdje je politika bolja, ista ili lošija od pravila niz vjetar")
    svg.text(24, 30, "Na koliko novih požara je politika bolja od pravila „niz vjetar“?", 18, INK, weight="bold")
    svg.text(24, 52, "Brojevi su požari (u zagradi: koliko novih požara). Opisna mjera, zapisana unaprijed; "
                     "ne odlučuje.", 13, INK2)
    x0, x1 = 230, 860
    legend(svg, x0, 84, [("bolja", GOOD), ("ista", MID), ("lošija", BAD)])
    for i, (name, t) in enumerate(rows):
        y = 104 + i * 44
        total = t["better"] + t["equal"] + t["worse"]
        svg.text(x0 - 12, y + 19, name, 13, INK, "end")
        x = x0
        for count, color in ((t["better"], GOOD), (t["equal"], MID), (t["worse"], BAD)):
            w = (x1 - x0) * count / total
            if count:
                svg.rect(x + 1, y, w - 2, 28, color, rx=4,
                         tip="%s: %d od %d" % (name, count, total))
                if w > 30:
                    svg.text(x + w / 2, y + 19, str(count), 13, "#ffffff" if color != MID else INK,
                             "middle", "bold")
            x += w
        svg.text(x1 + 8, y + 19, "%d%%" % round(100 * t["better"] / total), 12, INK2)
    svg.save(path)


def fig_loss(d, path):
    svg = Svg(900, 430, "Razlika po požaru prema tome koliko spasi pravilo niz vjetar, B=2")
    svg.text(24, 30, "Gdje RL agent gubi: razlika po požaru prema pravilu „niz vjetar“ (B=2)", 18, INK, weight="bold")
    svg.text(24, 52, "Svaka tačka je jedan novi požar (prosjek varijanti i 10 agenata).", 13, INK2)
    panels = [("v3", "samo RL agent (56 novih požara)"), ("A", "hibrid (187 novih požara)")]
    lo, hi = -40.0, 15.0
    for k, (key, title) in enumerate(panels):
        x0 = 80 + k * 420
        x1, top, bot = x0 + 380, 90, 360
        ymap = lambda v: top + (hi - v) / (hi - lo) * (bot - top)  # noqa: E731
        xmap = lambda v: x0 + v / 80.0 * (x1 - x0)  # noqa: E731
        yaxis(svg, x0, x1, ymap, lo, hi, 10.0, "%+.0f")
        for v in (0, 20, 40, 60, 80):
            svg.text(xmap(v), bot + 18, "%d%%" % v, 12, INK2, "middle")
        svg.text((x0 + x1) / 2, top - 10, title, 14, INK, "middle", "bold")
        svg.text((x0 + x1) / 2, bot + 38, "koliko spasi pravilo niz vjetar (%)", 12, INK2, "middle")
        for dw, diff in d["loss_scatter_B2"][key]:
            svg.circle(xmap(min(100 * dw, 80)), ymap(max(min(100 * diff, hi), lo)), 4, S1 if diff >= 0 else BAD,
                       opacity=0.75, tip="downwind %.1f%%, razlika %s" % (100 * dw, pp(diff)))
    svg.text(24, 415, "Plava = bolja od pravila, crvena = lošija; y u pp. "
                      "Tačke ispod −40 pp su na donjoj ivici (2 lijevo: do −42; 3 desno: do −51).",
             12, INK2)
    svg.save(path)


def fig_signal(d, path):
    svg = Svg(900, 440, "Šta se može naučiti: dobitak izbora iz opažanja naspram najboljeg fiksnog pravila")
    svg.text(24, 30, "Šta se uopšte može naučiti? Provjera prije treninga", 18, INK, weight="bold")
    svg.text(24, 52, "Koliko više spasi izbor sektora prema onome što agent vidi, nego najbolje fiksno pravilo "
                     "(95% interval).", 13, INK2)
    x0, x1, top, bot = 80, 880, 100, 360
    lo, hi = -3.0, 6.5
    ymap = lambda v: top + (hi - v) / (hi - lo) * (bot - top)  # noqa: E731
    yaxis(svg, x0, x1, ymap, lo, hi, 1.0, "%+.0f")
    svg.line(x0, ymap(1.0), x1, ymap(1.0), INK2, 1, "5 4")
    legend(svg, 80, 84, [("metoda najbližih susjeda", S1), ("linearni model", S2)])
    svg.text(x0 + 2 * (x1 - x0) / 6, ymap(1.0) - 6, "prag 1 pp", 12, INK2, "middle")
    groups = [(s, dec) for s in ("S0", "S1", "S2") for dec in ("prva (0 h)", "druga (12 h)")]
    col = (x1 - x0) / len(groups)
    names = dict(S0="ručne ekipe", S1="buldožeri, odmak 4", S2="buldožeri, odmak 7")
    for k, (s, dec) in enumerate(groups):
        cx = x0 + (k + 0.5) * col
        svg.text(cx, bot + 20, dec, 12, INK, "middle")
        if dec.startswith("prva"):
            svg.text(cx + col / 2, bot + 40, names[s], 13, INK, "middle", "bold")
        for j, (method, color) in enumerate((("knn", S1), ("ridge", S2))):
            r = [x for x in d["signal"] if x["setting"] == s and x["decision"] == dec and x["method"] == method][0]
            x = cx + (j - 0.5) * 28
            svg.line(x, ymap(100 * r["ci95"][0]), x, ymap(100 * r["ci95"][1]), color, 2.5, cap="round")
            svg.circle(x, ymap(100 * r["gain"]), 6, color, tip="%s %s %s: %s" % (s, dec, method, pp(r["gain"])))
    svg.text(24, 425, "Odmak = koliko ćelija ispred vatre se gradi linija. Samo druga odluka (12 h) s buldožerima ima "
                      "dobitak; prva (0 h) nigdje → hibrid.", 12, INK2)
    svg.save(path)


def fig_finetune(d, path):
    rows = d["finetune"]
    svg = Svg(900, 120 + 50 * len(rows), "Dodatni trening za zadani budžet B na 56 novih požara")
    svg.text(24, 30, "Pomaže li dodatni trening za zadani budžet B? (H1, pp, 95% interval)", 18, INK, weight="bold")
    svg.text(24, 52, "56 novih požara. Desno od 0 = trening za taj budžet pomaže. Nijedan test ne prelazi prag "
                     "(p u zagradi).", 13, INK2)
    x0, x1 = 330, 840
    lo, hi = -2.0, 3.0
    xmap = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)  # noqa: E731
    top, bot = 80, 90 + 50 * len(rows)
    v = lo
    while v <= hi + 1e-9:
        svg.line(xmap(v), top, xmap(v), bot, GRID if abs(v) > 1e-9 else ZERO, 1 if abs(v) > 1e-9 else 1.5)
        svg.text(xmap(v), bot + 18, "%+.0f" % v if v else "0", 12, INK2, "middle")
        v += 1.0
    svg.line(xmap(1.0), top, xmap(1.0), bot, INK2, 1, "5 4")
    svg.text(xmap(1.0) + 4, top + 10, "prag 1 pp", 12, INK2)
    for i, r in enumerate(rows):
        y = top + 30 + i * 50
        svg.text(x0 - 12, y + 5, "%s (%.2f)" % (FT_LABEL.get(r["test"], r["test"]), r["p_holm"]), 13, INK, "end")
        svg.line(xmap(100 * r["ci95"][0]), y, xmap(100 * r["ci95"][1]), y, S1, 2.5, cap="round")
        svg.circle(xmap(100 * r["mean"]), y, 7, S1, tip="%s: %s" % (r["test"], pp(r["mean"])))
        svg.text(xmap(100 * r["ci95"][1]) + 10, y + 4, "%+.2f" % (100 * r["mean"]), 12, INK, "start", "bold")
    svg.save(path)


FIGURES = dict(fig1_journey=fig_journey, fig2_signal_check=fig_signal, fig3_tests_by_budget=fig_tests,
               fig4_finetune=fig_finetune, fig5_loss_by_fire=fig_loss, fig6_wins=fig_wins)


def figures():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    for name, fn in FIGURES.items():
        fn(d, FIG / ("task057-%s.svg" % name))
        print("figure:", FIG / ("task057-%s.svg" % name))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("data", "figures"))
    ap.add_argument("--local-root", default=str(ROOT))
    a = ap.parse_args(argv)
    if a.command == "data":
        compute(a.local_root)
    else:
        figures()


if __name__ == "__main__":
    main()
