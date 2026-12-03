#!/usr/bin/env python3
"""
Thesis BAB 4 figures for topik A (campaign session S1), with Indonesian labels and the palette of the earlier BAB 4 figures,
except that shedding off / on is drawn in violet / teal (see MATI, HIDUP).

Reads analysis/results.json and, for the timeline figure, the stored HPA and pod records of block 1. Nothing here is a new
analysis: every mark is a stored value or a median of stored values.

Run with the bundled interpreter:
  PYTHONUTF8=1 tools/python312/python.exe scripts/thesis_topik_a_figures.py --out <dir>
"""

import argparse
import json
import re
import statistics as st
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
CAMPAIGN = REPO / "experiment-results-topik-a" / "kampanye-S1"
INK, INK2, MUTED, GRID, AXIS, SHADE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#efeeea"
ORANGE, BLUE = "#eb6834", "#2a78d6"
# Shedding off / on. The architecture diagrams of BAB 3 use orange for the rate metric and blue for request traffic, so the
# result charts no longer reuse those two colours. Pair checked with a palette validator: colour-blind ΔE 12.6, normal ΔE 30.3,
# both at least 3:1 against white; normal ΔE at least 16 from each diagram colour.
MATI, HIDUP = "#9c27b0", "#00897b"
WIDTH_IN = 14.5 / 2.54
ORDER = ["b1-mati", "laju-mati", "laju-mati-t", "dilayani-mati", "cpu-mati", "b1-hidup", "dilayani-hidup", "cpu-hidup", "laju-hidup"]
LABEL = {"b1-mati": "B1-mati", "cpu-mati": "CPU-mati", "laju-mati": "laju-mati", "laju-mati-t": "laju-mati-T",
         "b1-hidup": "B1-hidup", "cpu-hidup": "CPU-hidup", "laju-hidup": "laju-hidup",
         "dilayani-hidup": "dilayani-hidup", "dilayani-mati": "dilayani-mati"}
TABLE_ORDER = ["b1-mati", "cpu-mati", "laju-mati", "laju-mati-t", "dilayani-mati", "b1-hidup", "cpu-hidup", "laju-hidup", "dilayani-hidup"]
CONTRASTS = [("S1a", "b1-hidup", "laju-hidup", "H1a"), ("S1b", "b1-mati", "laju-mati", "H1b"), ("S5", "laju-mati", "laju-mati-t", "H5"),
             ("S2", "laju-mati", "cpu-mati", "H2"), ("S3", "cpu-hidup", "laju-hidup", "H3′"), ("S4a", "dilayani-hidup", "laju-hidup", "H4a")]

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.6, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False,
    "grid.color": GRID, "grid.linewidth": 0.5, "grid.linestyle": "-",
    "mathtext.fontset": "custom", "mathtext.rm": "Times New Roman", "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": "Times New Roman:bold", "savefig.dpi": 300, "figure.dpi": 100,
})


def num(v, d=2):
    s = f"{abs(v):,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("−" if v < 0 and float(f"{abs(v):.{d}f}") != 0 else "") + s


def axis_fmt(ax, axis="y", d=1):
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(FuncFormatter(lambda v, _p: num(v, d)))


def it(word):
    return r"$\mathit{" + word + "}$"


def colour(c):
    return MATI if c.endswith("mati") or c.endswith("mati-t") else HIDUP


def marker(c):
    return "s" if c.endswith("mati") or c.endswith("mati-t") else "o"


def save(fig, out, name):
    fig.savefig(out / f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)


def fig_fraction(runs, out):
    """One mark per block. Filled = full block, open = H3' block; the tick is the median over all blocks."""
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.4))
    order = TABLE_ORDER
    ys = list(range(len(order)))[::-1]
    for y, c in zip(ys, order):
        rs = sorted((r for r in runs if r["config"] == c), key=lambda r: r["block"])
        for j, r in enumerate(rs):
            off = ((j % 5) - 2) * 0.09
            full = r["block_type"] == "full"
            ax.scatter(r["fraction_bad"], y + off, s=11, marker=marker(c), linewidths=0.6, zorder=3,
                       facecolors=colour(c) if full else "white", edgecolors=colour(c), alpha=0.85)
        m = st.median(r["fraction_bad"] for r in rs)
        ax.plot([m, m], [y - 0.32, y + 0.32], color=INK, lw=1.1, zorder=4)
        ax.text(1.02, y, num(m, 4), va="center", fontsize=8, color=INK, transform=ax.get_yaxis_transform())
    ax.axhline(3.5, color=AXIS, lw=0.6)
    ax.set_yticks(ys, [LABEL[c] for c in order])
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axis_fmt(ax, "x")
    ax.set_xlabel("Fraksi permintaan buruk")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(handles=[Line2D([], [], marker="s", ls="", color=MATI, ms=4, label=f"{it('shedding')} mati"),
                       Line2D([], [], marker="o", ls="", color=HIDUP, ms=4, label=f"{it('shedding')} hidup, blok penuh"),
                       Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=HIDUP, ms=4, label="blok H3′"),
                       Line2D([], [], color=INK, lw=1.1, label="median")],
              loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=4, handletextpad=0.3, columnspacing=1.2)
    fig.tight_layout(pad=0.4)
    fig.subplots_adjust(right=0.91)
    save(fig, out, "gambar_4_1_fraksi_buruk")


def fig_composition(runs, out):
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.2))
    order = TABLE_ORDER
    ys = list(range(len(order)))[::-1]
    for y, c in zip(ys, order):
        rs = [r for r in runs if r["config"] == c]
        shed, other, slow = (st.median(r[k] for r in rs) for k in ("fraction_shed", "fraction_failed_other", "fraction_slow"))
        left = 0
        for val, col in ((shed, BLUE), (other, ORANGE), (slow, "#a3a19b")):
            if val > 0:
                ax.barh(y, val, left=left, height=0.62, linewidth=0, color=col)
                left += val
        parts = [num(v, 4) for v in (shed, other) if v > 0] + [num(slow, 4)]
        ax.text(1.02, y, " + ".join(parts), va="center", fontsize=8, color=INK, transform=ax.get_yaxis_transform())
    ax.axhline(3.5, color=AXIS, lw=0.6)
    ax.set_yticks(ys, [LABEL[c] for c in order])
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axis_fmt(ax, "x")
    ax.set_xlabel("Fraksi permintaan di jendela keluaran (median tiap komponen)")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(handles=[Patch(color=BLUE, label="ditolak (503)"), Patch(color=ORANGE, label="gagal lain"),
                       Patch(color="#a3a19b", label="lambat (> SLO)")],
              loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, handletextpad=0.4, columnspacing=1.4)
    fig.tight_layout(pad=0.4)
    fig.subplots_adjust(right=0.80)
    save(fig, out, "gambar_4_2_komposisi_fraksi_buruk")


def fig_differences(runs, lv, out):
    """Interval diagram: per contrast, the HL estimate and its interval (level as in the decision table) against the frozen
    margin of that contrast, on two x scales. Per-block points are not drawn (they are in the per-block appendix table);
    the right column keeps their sign count (positive / negative blocks)."""
    delta, margin = lv["delta"], lv["margin"]
    r1, r2, r4 = lv["RM1"], lv["RM2"], lv["RM4"]
    hl = {"S1a": r1["H1a"]["HL"], "S1b": r1["H1b"]["HL"], "S5": r1["H5"]["HL"], "S2": r1["H2"]["HL"], "S3": r2["HL"], "S4a": r4["HL"]}
    blocks = {}
    for r in runs:
        blocks.setdefault(r["block"], {})[r["config"]] = r["fraction_bad"]
    con = {n: (a, b, h) for n, a, b, h in CONTRASTS}
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(WIDTH_IN, 2.6), gridspec_kw={"height_ratios": [2, 4]})
    for ax, rows, band_rows in ((ax1, ["S1a", "S2"], {}), (ax2, ["S1b", "S5", "S3", "S4a"], {"S1b": delta, "S5": delta, "S3": margin, "S4a": delta})):
        ys = list(range(len(rows)))[::-1]
        for y, name in zip(ys, rows):
            a, b, h = con[name]
            pts = [(no, c[a] - c[b]) for no, c in sorted(blocks.items()) if a in c and b in c]
            if name in band_rows:
                w = band_rows[name]
                ax.add_patch(Rectangle((-w, y - 0.3), 2 * w, 0.6, color=SHADE, lw=0, zorder=0))
            e = hl[name]
            ax.plot([e["lower"], e["upper"]], [y, y], color=INK, lw=1.0, zorder=4)
            ax.scatter(e["estimate"], y, s=16, marker="D", color=INK, linewidths=0, zorder=5)
            pos, neg = sum(1 for _, v in pts if v > 0), sum(1 for _, v in pts if v < 0)
            ax.text(1.015, y, f"{pos} / {neg}", va="center", fontsize=8, color=INK, transform=ax.get_yaxis_transform())
        ax.axvline(0, color=INK2, lw=0.6, zorder=1)
        ax.set_yticks(ys, [f"{n} ({con[n][2]})" for n in rows])
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.grid(axis="x")
        ax.set_axisbelow(True)
    ax1.set_xlim(-0.05, 1.0)
    ax1.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axis_fmt(ax1, "x", 1)
    ax2.set_xlim(-0.032, 0.052)
    ax2.set_xticks([-0.02, 0, 0.02, 0.04])
    axis_fmt(ax2, "x", 2)
    ax2.set_xlabel("Selisih fraksi buruk di dalam blok (positif = konfigurasi kedua lebih baik)")
    ax1.text(1.015, 1.03, "+ / −", fontsize=8, color=INK2, transform=ax1.transAxes)
    ax1.set_title("(a) Efek besar", loc="left", fontsize=9, pad=3)
    ax2.set_title("(b) Efek kecil, skala diperbesar", loc="left", fontsize=9, pad=3)
    fig.legend(handles=[Line2D([], [], marker="D", ls="-", color=INK, ms=3.5, lw=1.0, label="HL dan interval"),
                        Patch(color=SHADE, label="±δ (S3: ±m)")],
               loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0), handletextpad=0.4, columnspacing=1.4)
    fig.tight_layout(pad=0.4, rect=(0, 0, 0.95, 0.91))
    save(fig, out, "gambar_4_3_interval_kontras")


def quantity(text):
    if isinstance(text, (int, float)):
        return float(text)
    m = re.fullmatch(r"(-?[\d.]+)([mkMun]?)", str(text))
    if not m:
        return None
    return float(m.group(1)) * {"": 1, "m": 1e-3, "k": 1e3, "M": 1e6, "u": 1e-6, "n": 1e-9}[m.group(2)]


def hpa_ratio(run_dir, t0):
    """(k6 t, current / target) from the stored HPA object. None marks a sample without a metric reading."""
    pts = []
    for line in open(run_dir / "hpa-timeline.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        if not rec.get("hpas"):
            continue
        h = rec["hpas"][0]
        spec = (h.get("metrics") or [{}])[0]
        tgt = cur = None
        kind = spec.get("type", "").lower()
        if kind in ("pods", "resource"):
            tv = spec[kind]["target"]
            tgt = quantity(tv.get("averageValue"))
            for m in h.get("current_metrics") or []:
                if m.get("type", "").lower() == kind:
                    cur = quantity(m[kind]["current"].get("averageValue"))
        pts.append((rec["ts"] - t0, cur / tgt if cur is not None and tgt else None))
    return pts


def ready_pods(run_dir, t0):
    pts = []
    for line in open(run_dir / "pod-timeline.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        n = 0
        for p in rec.get("pods", []):
            if p.get("app") == "shipping-rate-service" and not p.get("deleting"):
                if (p.get("conditions", {}).get("Ready") or {}).get("status") == "True":
                    n += 1
        pts.append((rec["ts"] - t0, n))
    return pts


def fig_timeline(runs, out, block=1):
    """Two stacked rows per shedding state, so every panel keeps a single y axis."""
    groups = (("mati", (("(a)", "laju-mati"), ("(b)", "laju-mati-t"), ("(c)", "cpu-mati"))),
              ("hidup", (("(d)", "laju-hidup"), ("(e)", "dilayani-hidup"), ("(f)", "cpu-hidup"))))
    fig, axes = plt.subplots(4, 3, figsize=(WIDTH_IN, 5.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.25, 1, 1.25]})
    for g, (_state, cols) in enumerate(groups):
        for col, (letter, c) in enumerate(cols):
            r = next(x for x in runs if x["config"] == c and x["block"] == block)
            d = CAMPAIGN / "runs" / r["run_id"]
            top, bot = axes[2 * g][col], axes[2 * g + 1][col]
            onset = r["t0"] + 120
            rp = [(t, n) for t, n in ready_pods(d, onset) if -30 <= t <= 420]
            top.step([p[0] for p in rp], [p[1] for p in rp], where="post", color=colour(c), lw=1.2)
            top.axhline(2, color=MUTED, lw=0.6, ls=(0, (3, 2)))
            hr = [(t, v) for t, v in hpa_ratio(d, onset) if -30 <= t <= 420]
            bot.axhline(1.1, color=MUTED, lw=0.7, ls=(0, (3, 2)))
            bot.plot([p[0] for p in hr], [p[1] if p[1] is not None else float("nan") for p in hr], color=colour(c), lw=1.0)
            miss = [p[0] for p in hr if p[1] is None and p[0] >= 0]
            if miss:
                bot.scatter(miss, [0.08] * len(miss), s=3, color=INK2, marker="|", linewidths=0.5)
            top.set_title(f"{letter} {LABEL[c]}", loc="left", fontsize=9, pad=3)
            top.set_ylim(0, 5)
            top.set_yticks([0, 2, 4])
            bot.set_ylim(0, 2.5)
            bot.set_yticks([0, 1, 2])
            for ax in (top, bot):
                ax.set_xlim(-30, 420)
                ax.set_xticks([0, 120, 240, 360])
                ax.grid(axis="y")
                ax.set_axisbelow(True)
            if col:
                top.set_yticklabels([])
                bot.set_yticklabels([])
    for row, label in ((0, f"{it('Pod')} Ready"), (1, "Bacaan / target"), (2, f"{it('Pod')} Ready"), (3, "Bacaan / target")):
        axes[row][0].set_ylabel(label)
    for ax in axes[3]:
        ax.set_xlabel("Detik sesudah lonjakan")
    fig.legend(handles=[Line2D([], [], color=MATI, lw=1.2, label=f"{it('shedding')} mati"),
                        Line2D([], [], color=HIDUP, lw=1.2, label=f"{it('shedding')} hidup"),
                        Line2D([], [], color=MUTED, lw=0.7, ls=(0, (3, 2)), label=r"$\mathrm{N}_{\mathrm{perlu}}$; 1,1 × target"),
                        Line2D([], [], color=INK2, marker="|", ls="", ms=5, label="bacaan tidak ada")],
               loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.0), handletextpad=0.4, columnspacing=1.2)
    fig.tight_layout(pad=0.4, rect=(0, 0, 1, 0.965))
    save(fig, out, "gambar_4_4_lintasan_blok_1")


def fig_tradeoff(runs, out):
    """Median of each configuration with minimum-maximum bars on both axes."""
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.4))
    pts = {}
    for c in ORDER:
        rs = [r for r in runs if r["config"] == c]
        x, y = [r["replica_s"] for r in rs], [r["fraction_bad"] for r in rs]
        pts[c] = (st.median(x), st.median(y), min(x), max(x), min(y), max(y))

    def draw(a, size):
        for c, (mx, my, x0, x1, y0, y1) in pts.items():
            a.plot([x0, x1], [my, my], color=colour(c), lw=0.7, zorder=2)
            a.plot([mx, mx], [y0, y1], color=colour(c), lw=0.7, zorder=2)
            a.scatter(mx, my, s=size, marker=marker(c), color=colour(c), linewidths=0, zorder=3)

    draw(ax, 22)
    ax.axvline(840, color=MUTED, lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.text(832, 0.62, "dua replika tetap\n(hitungan, tidak diuji)", fontsize=8, color=INK2, va="center", ha="right")
    ax.text(445, 0.985, "B1-mati, laju-mati,\nlaju-mati-T, dilayani-mati", fontsize=8, color=INK, va="center")
    ax.text(445, 0.8247, "B1-hidup", fontsize=8, color=INK, va="center")
    ax.text(1463, 0.37, "CPU-mati", fontsize=8, color=INK, ha="center")
    ax.set_xlim(300, 1800)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axis_fmt(ax)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: num(v, 0)))
    ax.set_xlabel("Replika-detik di jendela keluaran")
    ax.set_ylabel("Fraksi permintaan buruk")
    ax.grid(True)
    ax.set_axisbelow(True)
    ins = ax.inset_axes([0.60, 0.46, 0.38, 0.46])
    draw(ins, 18)
    ins.set_xlim(750, 1150)
    ins.set_ylim(0.09, 0.19)
    ins.set_xticks([800, 900, 1000, 1100])
    ins.set_yticks([0.10, 0.14, 0.18])
    ins.tick_params(labelsize=7)
    axis_fmt(ins, d=2)
    ins.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: num(v, 0)))
    ins.grid(True)
    ins.text(pts["laju-hidup"][0] + 6, pts["laju-hidup"][1] + 0.0035, LABEL["laju-hidup"], fontsize=7.5, color=INK)
    ins.text(pts["dilayani-hidup"][0] + 27, pts["dilayani-hidup"][1] - 0.0085, LABEL["dilayani-hidup"], fontsize=7.5, color=INK)
    ins.text(pts["cpu-hidup"][0] - 6, pts["cpu-hidup"][1] + 0.0035, LABEL["cpu-hidup"], fontsize=7.5, color=INK, ha="right")
    ax.legend(handles=[Line2D([], [], marker="s", ls="", color=MATI, ms=4, label=f"{it('shedding')} mati"),
                       Line2D([], [], marker="o", ls="", color=HIDUP, ms=4, label=f"{it('shedding')} hidup")],
              loc="lower right", ncol=2, handletextpad=0.3, columnspacing=1.0)
    fig.tight_layout(pad=0.4)
    save(fig, out, "gambar_4_5_replika_detik")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res = json.load(open(CAMPAIGN / "analysis" / "results.json", encoding="utf-8"))
    lv = res["inference"]["levels"]["delta"]
    runs = res["runs"]
    fig_fraction(runs, out)
    fig_composition(runs, out)
    fig_differences(runs, lv, out)
    fig_timeline(runs, out)
    fig_tradeoff(runs, out)
    print("written", out)


if __name__ == "__main__":
    main()
