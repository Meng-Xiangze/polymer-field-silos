#!/usr/bin/env python3
"""v2 Figures 4 and 5: medians and percentiles only (no means)."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from journal_style import FIELD_COLORS, setup_style, thin_spines, community_label_map
import impact_stats as v2

ROOT = Path(__file__).resolve().parent.parent
F = v2.F
TXT = {
    True: dict(ylab="OpenAlex 2-yr citedness of the publishing journal", a="Distribution", b="Share by 2-yr citedness band",
               all="all", excl="excl.\nPDS", pds="PDS 8.7", mac="Macromolecules 5.8", t15="15", pct="% of papers",
               bands=["<5", "5–10", "10–15", "≥15"], above="above 30", med="median", box="P25–P75", wh="P10–P90",
               xa="OpenAlex 2-yr citedness of the publishing journal", ya="Percentile within community",
               fa="All papers", fb="PDS excluded", eq="PDS percentile\nin Polymer aging", eqx="PDS value percentile in\nPolymer aging (excl. PDS)"),
    False: dict(ylab="发表期刊的 OpenAlex 两年篇均被引", a="分布", b="按两年篇均被引分段的占比",
                all="全部", excl="除\nPDS", pds="PDS 8.7", mac="Macromolecules 5.8", t15="15", pct="论文占比 %",
                bands=["<5", "5–10", "10–15", "≥15"], above="高于 30", med="中位数", box="P25–P75", wh="P10–P90",
                xa="发表期刊的 OpenAlex 两年篇均被引", ya="社区内百分位",
                fa="全部论文", fb="排除 PDS", eq="PDS 在聚合物\n老化中的百分位", eqx="PDS 值在聚合物老化\n（排除 PDS）中的百分位"),
}
NEAR_ZH = {}


def save(fig, path):
    with plt.rc_context({"savefig.bbox": "tight"}):
        fig.savefig(path, dpi=600, facecolor="white")
        fig.savefig(path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print("Wrote", path)


def _raincloud_v1(ax, x, vals, color, rng, filled=True, width=0.36):
    """v1 raincloud (analyze_journal_impact._raincloud) without the mean marker."""
    q1, q3 = np.percentile(vals, [25, 75]); iqr = q3 - q1
    core = vals[(vals >= q1 - 1.5 * iqr) & (vals <= q3 + 1.5 * iqr)]
    if len(core) < 4: core = vals
    parts = ax.violinplot([core], positions=[x], widths=width, showmeans=False, showmedians=False, showextrema=False)
    for body in parts["bodies"]:
        body.set_facecolor(color); body.set_edgecolor(color); body.set_alpha(0.28 if filled else 0.16); body.set_linewidth(0.5)
    jitter = rng.uniform(-width * 0.18, width * 0.18, size=len(vals))
    ax.scatter(np.full(len(vals), x) + jitter, vals, s=5, color=color, alpha=0.28, linewidths=0, zorder=2, rasterized=True)
    bp = ax.boxplot([vals], positions=[x], widths=width * 0.32, showfliers=False, patch_artist=True,
                    medianprops={"color": "#1a1a1a", "linewidth": 1.0},
                    whiskerprops={"color": "#333333", "linewidth": 0.6}, capprops={"color": "#333333", "linewidth": 0.6},
                    boxprops={"facecolor": color if filled else "white", "edgecolor": color, "linewidth": 0.8, "alpha": 0.95}, zorder=3)
    if not filled:
        for box in bp["boxes"]:
            box.set_hatch("///"); box.set_alpha(1.0)
    import matplotlib.colors as _mc
    _dark = tuple(c * 0.55 for c in _mc.to_rgb(color)) + (1.0,)
    for box in bp["boxes"]:
        box.set_edgecolor(_dark); box.set_linewidth(0.9)  # visible darker outline on IQR box


def fig4(papers, en):
    """Fig. 4 in the v1 visual style (analyze_journal_impact.plot_impact), medians only, v2 data."""
    from scipy.stats import mannwhitneyu
    import analyze_journal_impact as aji
    from matplotlib.patches import Patch as _P
    from journal_style import OKABE, community_label_map
    setup_style()
    if en:
        t_a, t_b = "Journal 2-yr citedness", "Share by 2-yr citedness band"
        legend_median = "Median"; ylab_a = "OpenAlex 2-yr citedness of the publishing journal"; ylab_b = "% of papers"
        all_lab, excl_lab = "all", "excl."; legend_all, legend_excl = "all papers", "excl. PDS"
        pds_lab, mac_lab, t15_lab = "PDS (8.7)", "Macromolecules (5.9)", "≥15"
    else:
        t_a, t_b = "期刊两年篇均被引", "按两年篇均被引分段的占比"
        legend_median = "中位数"; ylab_a = "发表期刊的 OpenAlex 两年篇均被引"; ylab_b = "论文占比 %"
        all_lab, excl_lab = "全部", "除 PDS"; legend_all, legend_excl = "全部论文", "除 PDS"
        pds_lab, mac_lab, t15_lab = "PDS (8.7)", "Macromolecules (5.9)", "≥15"
    field_labs = community_label_map(en)
    tier_labs = ["<5", "5–10", "10–15", "≥15"]
    POS = aji.POS; GROUP_MID = aji.GROUP_MID
    data = {(f, e): v2.vals(papers, f, e) for f in F for e in (False, True)}
    fig = plt.figure(figsize=(7.2, 4.05), dpi=600); fig.patch.set_facecolor("white")
    y0, h = 0.175, 0.645; title_y = 0.965; gap = 0.0; h_top = 0.096; h_bot = h - h_top - gap  # Origin-style break at 30: lower 0-30 and compressed upper 30-60 (~15%) abut
    left_a, width_a = 0.086, 0.515; left_b, width_b = 0.682, 0.240
    ax_bot = fig.add_axes([left_a, y0, width_a, h_bot])
    ax_top = fig.add_axes([left_a, y0 + h_bot + gap, width_a, h_top], sharex=ax_bot)
    ax_b = fig.add_axes([left_b, y0, width_b, h])
    POS = {"aging_all": 0.0, "catalytic_all": 1.0, "battery_all": 2.0}
    series = [("aging", False, POS["aging_all"], True), ("catalytic", False, POS["catalytic_all"], True),
              ("battery", False, POS["battery_all"], True)]
    for ax in (ax_bot, ax_top):
        rng_i = np.random.default_rng(42)
        for f, e, x, filled in series:
            _raincloud_v1(ax, x, data[(f, e)], FIELD_COLORS[f], rng_i, filled=filled)
        ax.set_xlim(-0.45, 2.45); ax.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0); ax.set_axisbelow(True); thin_spines(ax)
    ax_bot.set_ylim(0, 30); ax_bot.set_yticks([0, 5, 10, 15, 20, 25, 30])
    ax_top.set_ylim(30, max(60.0, float(np.ceil(max(np.max(v) for v in data.values()))))); ax_top.set_yticks([40, 50, 60])
    # every point fully visible: each segment keeps only its own points (<=30 lower, >30 upper), drawn unclipped
    from matplotlib.collections import PathCollection as _PC
    for _ax, _keep in ((ax_bot, lambda y: y <= 30.0), (ax_top, lambda y: y > 30.0)):
        for _c in _ax.collections:
            if isinstance(_c, _PC):
                _o = _c.get_offsets(); _c.set_offsets(_o[_keep(np.asarray(_o)[:, 1])]); _c.set_clip_on(False)
    ax_top.spines["bottom"].set_visible(False); ax_top.tick_params(axis="x", bottom=False, labelbottom=False)
    # one double-slash break mark on the y-axis at 30 (segments abut, single axis line)
    from matplotlib.patches import Polygon as _Poly
    _W, _H = fig.get_size_inches(); _xb, _yb = left_a, y0 + h_bot
    _fx, _fy, _sep = 0.055 / _W, 0.030 / _H, 0.026 / _H
    fig.patches.append(_Poly([(_xb - _fx, _yb - _fy - _sep / 2), (_xb + _fx, _yb + _fy - _sep / 2),
                              (_xb + _fx, _yb + _fy + _sep / 2), (_xb - _fx, _yb - _fy + _sep / 2)],
                             closed=True, transform=fig.transFigure, facecolor="white", edgecolor="none", zorder=10))
    for _d in (-_sep / 2, _sep / 2):
        fig.lines.append(plt.Line2D((_xb - _fx, _xb + _fx), (_yb - _fy + _d, _yb + _fy + _d), transform=fig.transFigure,
                                    color="#444444", lw=0.7, zorder=11))
    ax_bot.axhline(8.72, color="#555555", lw=0.7, ls="--", zorder=1.5)
    ax_bot.axhline(5.85, color="#555555", lw=0.7, ls=(0, (4, 1.5, 1, 1.5)), zorder=1.5)
    ax_bot.axhline(15.0, color="#333333", lw=0.7, ls=":", alpha=0.95, zorder=1.5)
    ax_bot.text(-0.41, 15.0 + 0.35, t15_lab, ha="left", va="bottom", fontsize=7.0, color="#333333")
    aji._median_callout(ax_bot, 0.5, 8.72, pds_lab, ha="center", va="bottom", dy=0.42)
    aji._median_callout(ax_bot, 0.5, 5.85, mac_lab.replace(" (", "\n("), ha="center", va="top", dy=-0.42)
    a, c, b = data[("aging", False)], data[("catalytic", False)], data[("battery", False)]
    p_ac, p_ab, p_cb = (mannwhitneyu(x1, x2).pvalue for x1, x2 in ((a, c), (a, b), (c, b)))
    aji._bracket(ax_top, POS["aging_all"], POS["catalytic_all"], 63.5, aji.stars(p_ac), dh=2.7)
    aji._bracket(ax_top, POS["catalytic_all"], POS["battery_all"], 63.5, aji.stars(p_cb), dh=2.7)
    aji._bracket(ax_top, POS["aging_all"], POS["battery_all"], 72.0, aji.stars(p_ab), dh=2.7)
    print("Fig4 stars", aji.stars(p_ac), aji.stars(p_ab), aji.stars(p_cb), f"{p_ac:.2g} {p_ab:.2g} {p_cb:.3g}")
    ax_bot.set_xticks([POS["aging_all"], POS["catalytic_all"], POS["battery_all"]])
    ax_bot.set_xticklabels([field_labs[f] for f in F], fontsize=8.0, linespacing=0.95)
    ax_bot.tick_params(axis="x", length=0, pad=2); ax_bot.tick_params(axis="y", labelsize=7.6); ax_top.tick_params(axis="y", labelsize=7.6)

    def _fig_x(ax, xd):
        x0, x1 = ax.get_xlim(); pos = ax.get_position(); return pos.x0 + (xd - x0) / (x1 - x0) * pos.width
    group_label_y = y0 - 0.055
    group_kw = dict(ha="center", va="top", fontsize=8.0, color="#1a1a1a", linespacing=0.95)
    fig.text(0.018, y0 + h / 2.0, ylab_a, va="center", rotation="vertical", fontsize=8.4)
    handles = [Line2D([0], [0], color="#111111", lw=1.5, solid_capstyle="butt", label=legend_median)]
    ax_bot.legend(handles=handles, loc="upper left", fontsize=7.2, frameon=False, handlelength=1.55, borderpad=0.15,
                  labelspacing=0.30, handletextpad=0.45)
    title_kw = dict(ha="left", va="bottom", fontsize=9, fontweight="bold", color="#1a1a1a")
    fig.text(left_a - 0.048, title_y, f"a  {t_a}", **title_kw)
    tier_colors = {"<5": "#D9D9D9", "5–10": OKABE["sky"], "10–15": OKABE["orange"], "≥15": OKABE["vermillion"]}
    pos_b = {"aging_all": 0.00, "catalytic_all": 1.00, "battery_all": 2.00}
    group_mid_b = {"aging": 0.33, "catalytic": 1.79, "battery": 3.00}
    bar_specs = [("aging", False, pos_b["aging_all"]), ("catalytic", False, pos_b["catalytic_all"]),
                 ("battery", False, pos_b["battery_all"])]
    edges = [0, 5, 10, 15, np.inf]; pct_y_15, pct_y_10 = 103.2, 111.0
    for f, e, x in bar_specs:
        v = data[(f, e)]; bottom = 0.0
        for k, lab in enumerate(tier_labs):
            hgt = 100 * np.mean((v >= edges[k]) & (v < edges[k + 1]))
            ax_b.bar(x, hgt, width=0.5, bottom=bottom, color=tier_colors[lab], edgecolor="white", linewidth=0.4, zorder=2)
            bottom += hgt
        for yy, thr in ((pct_y_15, 15), (pct_y_10, 10)):
            ax_b.text(x, yy, f"{100 * np.mean(v >= thr):.1f}%", ha="center", va="bottom", fontsize=6.4, color="#1a1a1a",
                      fontweight="bold", clip_on=False, zorder=3)
    ax_b.set_xticks(list(pos_b.values())); ax_b.set_xticklabels([field_labs[f] for f in F], fontsize=8.0, linespacing=0.95)
    ax_b.tick_params(axis="x", length=0, pad=2); ax_b.tick_params(axis="y", labelsize=7.6); ax_b.set_xlim(-0.5, 2.5)
    group_x_b = {"aging": group_mid_b["aging"] - 0.04, "catalytic": group_mid_b["catalytic"] - 0.08, "battery": group_mid_b["battery"] + 0.10}
    ax_b.set_ylabel(ylab_b, fontsize=9); ax_b.set_ylim(0, 100)

    def _fig_y(ax, yd):
        a0, a1 = ax.get_ylim(); pos = ax.get_position(); return pos.y0 + (yd - a0) / (a1 - a0) * pos.height
    key_kw = dict(ha="right", va="bottom", fontsize=6.2, fontweight="bold", color="#1a1a1a")
    fig.text(_fig_x(ax_b, -0.62), _fig_y(ax_b, pct_y_10), "≥10", **key_kw)
    fig.text(_fig_x(ax_b, -0.62), _fig_y(ax_b, pct_y_15), "≥15", **key_kw)
    ax_b.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0); ax_b.set_axisbelow(True); thin_spines(ax_b)
    ax_b.legend(handles=[_P(facecolor=tier_colors[lab], edgecolor="none", label=lab) for lab in tier_labs], loc="upper left",
                fontsize=7.4, frameon=False, handlelength=1.0, bbox_to_anchor=(1.02, 1.0), borderpad=0.2, labelspacing=0.35)
    fig.text(left_b - 0.048, title_y, f"b  {t_b}", **title_kw)
    out = ROOT / "figures" / ("journal_impact_en.png" if en else "journal_impact.png")
    # crop only the empty bottom margin; keep the full width/top so layout is unchanged
    from matplotlib.transforms import Bbox
    fig.canvas.draw(); tb = fig.get_tightbbox(fig.canvas.get_renderer())
    W, H = fig.get_size_inches(); crop = Bbox([[0, max(0, tb.y0 - 0.06)], [max(W, tb.x1 + 0.06), H]])
    with plt.rc_context({"savefig.bbox": None}):
        fig.savefig(out, dpi=600, facecolor="white", bbox_inches=crop)
        fig.savefig(out.with_suffix(".pdf"), facecolor="white", bbox_inches=crop, metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(out.with_suffix(".svg"), facecolor="white", bbox_inches=crop, metadata={"Date": None})
    plt.close(fig); print("Wrote", out)


def fig5(papers, eq, en):
    setup_style(); t = TXT[en]; labs = community_label_map(en)
    fig, ax0 = plt.subplots(1, 1, figsize=(4.6, 3.6)); axes = [ax0]
    fig.subplots_adjust(left=0.13, right=0.97, bottom=0.15, top=0.92)
    for k, (ax, excl) in enumerate(zip(axes, (False,))):
        rows = [r for r in eq if r["scope"] == ("excl_PDS" if excl else "all")]
        pct = rows[0]["pds_pct_mid"]
        for f in F:
            v = np.sort(v2.vals(papers, f, excl)); y = 100 * (np.arange(1, v.size + 1) - 0.5) / v.size
            ax.step(v, y, where="post", color=FIELD_COLORS[f], lw=1.2, label=labs[f].replace("\n", " " if en else ""))
        ax.axhline(pct, color="#444", lw=0.7, ls="--")
        ax.text(29.6, pct - 2.5, f"{t['eqx' if excl else 'eq']}\n{pct:.1f}", fontsize=6.2, ha="right", va="top", color="#333", linespacing=1.1, zorder=7)
        lab_y = {"aging": 76, "catalytic": 62, "battery": 48}
        for r, f in zip(rows, F):
            x = r["value_at_pct"]
            pds_anchor = excl and f == "aging"
            if pds_anchor: x = r["pds_value"]
            ax.plot([x], [pct], marker="o", ms=5.0, mfc=FIELD_COLORS[f], mec="white", mew=0.8, zorder=5)
            ax.plot([x, x], [0, pct], color=FIELD_COLORS[f], lw=0.6, ls=":", zorder=1)
            nm = r["nearest1"].split(" (")[0]
            short = {"Polymer Degradation and Stability": "PDS", "Angewandte Chemie International Edition": "Angew. Chem. Int. Ed.",
                     "Advanced Functional Materials": "Adv. Funct. Mater.", "Environmental Pollution": "Environ. Pollut."}.get(nm, nm)
            side = -1 if f == "catalytic" else 1
            jv = float(r["nearest1"].split(" (")[1].split(";")[0])
            lab = f"PDS  {x:.1f}" if pds_anchor else f"{short}  {x:.1f}" if abs(jv - x) < 0.05 else (f"{x:.1f}  (nearest: {short} {jv:.1f})" if en else f"{x:.1f}（最近: {short} {jv:.1f}）")
            ax.text(x + 0.35 * side, 3, lab, rotation=90, fontsize=6.6, ha="right" if side < 0 else "left",
                    va="bottom", color=FIELD_COLORS[f], zorder=6)
        ax.set_xlim(0, 30); ax.set_ylim(0, 100); ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
        ax.grid(color="#EEEEEE", lw=0.5, zorder=0); thin_spines(ax)
        ax.set_xlabel(t["xa"], fontsize=7.6)
        pass
    axes[0].set_ylabel(t["ya"], fontsize=8)
    axes[0].legend(loc="center right", fontsize=6.8, handlelength=1.4)
    save(fig, ROOT / "figures" / ("journal_anchors_en.png" if en else "journal_anchors.png"))


if __name__ == "__main__":
    papers, _, _ = v2.sample_papers()
    eq = json.loads((ROOT / "results/impact.json").read_text())["equivalence"]
    for en in (True, False):
        fig4(papers, en); fig5(papers, eq, en)
