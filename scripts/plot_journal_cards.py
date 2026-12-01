"""v2 Figure 6: percentile matching as journal cards, in the original cover-card
style of the 2026-11-30 journal_anchors figure (analyze_journal_impact.py:
_draw_cover, _draw_seal, publisher marks). Values come from results/impact.json."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import analyze_journal_impact as aji
from journal_style import setup_style

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "results/impact.json").read_text())
EQ = {(r["scope"], r["community"]): r for r in D["equivalence"]}
REF = {(r["journal"], r["community"]): r for r in D["reference_journals"]}
ACS_BLUE = "#1F4E8C"


def f1(x):
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(repr(round(float(x), 6))).quantize(Decimal("0.1"), ROUND_HALF_UP))


def ordn(x):
    s = f1(x); last = s[-1]
    return s + {"1": "st", "2": "nd", "3": "rd"}.get(last, "th")


def _draw_acs_mark(ax, cx, cy, scale, fg, fonts, max_width=None):
    """Original typographic ACS badge + AMERICAN CHEMICAL SOCIETY masthead (not the official logo)."""
    b = scale * 0.86; gap = scale * 0.30; ptd = aji._pt_to_data(ax)
    fs_b = aji._mark_fs(scale, 7.8); fs_name = aji._mark_fs(scale, 6.4)
    lines = ("AMERICAN", "CHEMICAL SOCIETY")
    if max_width is not None and ptd:
        fs_name = aji._fit_fontsize(ax, lines, fonts["mark"], fs_name, (0.86 * max_width - b - gap) / ptd, min_fs=4.8)
    text_w = max(aji._text_wh_pt(ax, s, fs_name, fonts["mark"])[0] for s in lines) * ptd
    total = b + gap + text_w
    if max_width is not None and total > max_width:
        k = max_width / total; b *= k; gap *= k; fs_b *= k; fs_name *= k; total = max_width
    left = cx - total / 2.0; bx = left + b / 2.0
    ax.add_patch(FancyBboxPatch((bx - b / 2, cy - b / 2), b, b, boxstyle="round,pad=0,rounding_size=%f" % (b * 0.18),
                                facecolor=ACS_BLUE, edgecolor="none", zorder=6, clip_on=False))
    ax.text(bx, cy - scale * 0.01, "ACS", ha="center", va="center", fontsize=fs_b, fontproperties=fonts["mark_blk"],
            color="#FFFFFF", zorder=7, clip_on=False)
    ax.text(bx + b / 2 + gap, cy, "AMERICAN\nCHEMICAL SOCIETY", ha="left", va="center", fontsize=fs_name,
            fontproperties=fonts["mark"], color=fg, zorder=7, clip_on=False, linespacing=1.12)


def _draw_interp_mark(ax, cx, cy, scale, fg, fonts, max_width=None):
    """No publisher: the card is an interpolated value, not a journal."""
    ax.text(cx, cy, "NO SINGLE JOURNAL", ha="center", va="center", fontsize=aji._mark_fs(scale, 7.6),
            fontproperties=fonts["mark"], color=fg, zorder=7, clip_on=False)


def _draw_interp_mark_zh(ax, cx, cy, scale, fg, fonts, max_width=None):
    ax.text(cx, cy, "非单一期刊", ha="center", va="center", fontsize=aji._mark_fs(scale, 8.4),
            fontproperties=fonts["cjk_b"], color=fg, zorder=7, clip_on=False)


def _draw_springer_mark(ax, cx, cy, scale, fg, fonts, max_width=None):
    """Original typographic SPRINGER NATURE masthead (not the official logo)."""
    fs = aji._mark_fs(scale, 8.2); ptd = aji._pt_to_data(ax)
    if max_width is not None and ptd:
        fs = aji._fit_fontsize(ax, "SPRINGER NATURE", fonts["mark"], fs, 0.9 * max_width / ptd, min_fs=4.8)
    ax.text(cx, cy, "SPRINGER NATURE", ha="center", va="center", fontsize=fs, fontproperties=fonts["mark"],
            color=fg, zorder=7, clip_on=False)


_orig_mark = aji._draw_publisher_mark


def _mark(ax, publisher, cx, cy, scale, fg, fonts, max_width=None):
    extra = {"springer": _draw_springer_mark, "acs": _draw_acs_mark, "interp": _draw_interp_mark, "interp_zh": _draw_interp_mark_zh}
    if publisher in extra:
        return extra[publisher](ax, cx, cy, scale, fg, fonts, max_width)
    return _orig_mark(ax, publisher, cx, cy, scale, fg, fonts, max_width)


aji._draw_publisher_mark = _mark

# Same cover-row function, with captions allowed to run a little under the seal
# column (row a needs "spanning percentiles"). Nothing else in the layout changes.
import inspect
_src = inspect.getsource(aji._draw_cover_panel).replace("def _draw_cover_panel(", "def _draw_cover_panel_wide(", 1)
assert "max_half = card_w / 2.0 + seal_gap - 0.008" in _src
_src = _src.replace("max_half = card_w / 2.0 + seal_gap - 0.008", "max_half = card_w / 2.0 + seal_gap + 0.20")
exec(_src, aji.__dict__)

PDS = dict(lines_en=("POLYMER", "DEGRADATION", "AND STABILITY"), lines_zh=("聚合物降解", "与稳定性"),
           kicker_en="PDS", kicker_zh="PDS", bg="#2A4556", fg="#F4F1EA", accent="#E0C983", publisher="elsevier")
ANGEW = dict(lines_en=("ANGEWANDTE", "CHEMIE", "INTERNATIONAL", "EDITION"), lines_zh=("应用化学", "国际版"),
             kicker_en="", kicker_zh="", bg="#1A1010", fg="#F4F1EA", accent="#E0C983", publisher="wiley")
AFM = dict(lines_en=("ADVANCED", "FUNCTIONAL", "MATERIALS"), lines_zh=("先进功能材料",),
           kicker_en="", kicker_zh="", bg="#0E0E12", fg="#F4F1EA", accent="#E0C983", publisher="wiley")
MACRO = dict(lines_en=("MACRO-", "MOLECULES"), lines_zh=("大分子",),
             kicker_en="", kicker_zh="", bg="#22324A", fg="#F4F1EA", accent="#E0C983", publisher="acs")
POLYMER = dict(lines_en=("POLYMER",), lines_zh=("聚合物",), kicker_en="", kicker_zh="",
               bg="#2E3B2C", fg="#F4F1EA", accent="#E0C983", publisher="elsevier")
JAAP = dict(lines_en=("JOURNAL OF", "ANALYTICAL", "AND APPLIED", "PYROLYSIS"), lines_zh=("分析与应用", "热解学报"),
            kicker_en="", kicker_zh="", bg="#3A2418", fg="#F4F1EA", accent="#E0C983", publisher="elsevier")
NANORES = dict(lines_en=("NANO", "RESEARCH"), lines_zh=("纳米研究",), kicker_en="", kicker_zh="",
               bg="#13283F", fg="#F4F1EA", accent="#E0C983", publisher="springer")
JECE = dict(lines_en=("JOURNAL OF", "ENVIRONMENTAL", "CHEMICAL", "ENGINEERING"), lines_zh=("环境化学", "工程杂志"),
            kicker_en="", kicker_zh="", bg="#1F3A2E", fg="#F4F1EA", accent="#E0C983", publisher="elsevier")
SMALL = dict(lines_en=("SMALL",), lines_zh=("SMALL",), kicker_en="", kicker_zh="",
             bg="#3B1F2B", fg="#F4F1EA", accent="#E0C983", publisher="wiley")
COVERS = {"Small": SMALL, "Polymer Degradation and Stability": PDS, "Angewandte Chemie International Edition": ANGEW,
          "Advanced Functional Materials": AFM, "Macromolecules": MACRO, "Polymer": POLYMER,
          "Journal of Analytical and Applied Pyrolysis": JAAP, "Nano Research": NANORES,
          "Journal of environmental chemical engineering": JECE}
SHORT = {"Advanced Functional Materials": "ADV. FUNCT. MATER.", "Small": "SMALL"}
INTERP = dict(lines_en=("INTERPOLATED", "VALUE"), lines_zh=("插值",),
              kicker_en="NEAREST JOURNAL\nADV. FUNCT. MATER. 18.5", kicker_zh="NEAREST JOURNAL\nADV. FUNCT. MATER. 18.5",
              bg="#4A4F55", fg="#F4F1EA", accent="#E0C983", publisher="interp")


def spec(base, value, sub_en, sub_zh):
    return {**base, "value": float(f1(value)), "sub_en": sub_en, "sub_zh": sub_zh, "issn": "", "abbrev": ""}


def _journals(papers, f):
    js = {}
    for r in papers:
        if r["field"] != f or r.get("oa_2yr") is None: continue
        js.setdefault(r["journal"], {"journal": r["journal"], "v": r["oa_2yr"], "n": 0})["n"] += 1
    return list(js.values())


def anchor_row(papers, jname, en):
    """Percentile of journal jname in Polymer aging (tied-block midpoint), and same-percentile cards elsewhere."""
    import impact_stats as v2
    import numpy as np
    val = next(r["oa_2yr"] for r in papers if r["journal"] == jname and r.get("oa_2yr") is not None)
    blk = v2.pct_block(v2.vals(papers, "aging"), val); pm = blk["p_mid"]
    cards = [spec(COVERS[jname], val,
                  f"Polymer aging\nspanning percentiles\n{f1(blk['p_lt'])}–{f1(blk['p_le'])} (midpoint {f1(pm)})",
                  f"聚合物老化\n百分位区间 {f1(blk['p_lt'])}–{f1(blk['p_le'])}\n（中点 {f1(pm)}）")]
    info = {"journal": jname, "value": val, "p_lt": blk["p_lt"], "p_le": blk["p_le"], "p_mid": pm}
    for f, cen, czh in (("catalytic", "Chemical recycling", "化学回收"), ("battery", "Battery aging", "电池老化")):
        y = float(np.percentile(v2.vals(papers, f), pm))
        near = sorted(_journals(papers, f), key=lambda j: (abs(j["v"] - y), -j["n"], j["journal"]))[0]
        exact = abs(round(near["v"], 1) - y) < 0.05 and near["journal"] in COVERS
        nearest_card = (not exact) and near["journal"] in COVERS
        info[f] = {"value_at_pct": y, "nearest": near["journal"], "nearest_v": near["v"], "n": near["n"], "card": "journal" if exact else "interpolated"}
        if nearest_card:
            cards.append(spec(COVERS[near["journal"]], near["v"], f"{cen}\n{ordn(pm)} percentile\ninterpolated value {f1(y)}",
                              f"{czh}\n第 {f1(pm)} 百分位\n插值 {f1(y)}"))
        elif exact:
            cards.append(spec(COVERS[near["journal"]], near["v"], f"{cen}\n{ordn(pm)} percentile", f"{czh}\n第 {f1(pm)} 百分位"))
        else:
            it = dict(INTERP); it["publisher"] = "interp" if en else "interp_zh"
            nm = SHORT.get(near["journal"], near["journal"].upper())
            it["kicker_en"] = it["kicker_zh"] = f"NEAREST JOURNAL\n{nm} {f1(near['v'])}"
            cards.append(spec(it, y, f"{cen}\n{ordn(pm)} percentile\n(interpolated)", f"{czh}\n第 {f1(pm)} 百分位\n（插值）"))
    return cards, info


def build(en):
    import impact_stats as v2
    setup_style()
    papers, _, _ = v2.sample_papers()
    a = [EQ[("all", c)] for c in ("Polymer aging", "Chemical recycling", "Battery aging")]
    b = [EQ[("excl_PDS", c)] for c in ("Polymer aging", "Chemical recycling", "Battery aging")]
    pds = REF[("Polymer Degradation and Stability", "Polymer aging")]
    pa, pb = a[0]["pds_pct_mid"], b[0]["pds_pct_mid"]
    def jv(r): return float(r["nearest1"].split(" (")[1].split(";")[0])
    row_a, info_a = anchor_row(papers, "Polymer Degradation and Stability", en)
    interp = dict(INTERP); interp["publisher"] = "interp" if en else "interp_zh"
    row_b = [spec(PDS, pds["value"], f"Polymer aging (excl. PDS)\nPDS value at the\n{ordn(pb)} percentile",
                  f"聚合物老化（除 PDS）\nPDS 值位于\n第 {f1(pb)} 百分位"),
             spec(ANGEW, jv(b[1]), f"Chemical recycling\n{ordn(pb)} percentile", f"化学回收\n第 {f1(pb)} 百分位"),
             spec(interp, b[2]["value_at_pct"], f"Battery aging\n{ordn(pb)} percentile\n(interpolated)",
                  f"电池老化\n第 {f1(pb)} 百分位\n（插值）")]
    row_c, info_c = anchor_row(papers, "Polymer", en)
    row_d, info_d = anchor_row(papers, "Macromolecules", en)
    if en:
        print(json.dumps({"a": info_a, "c": info_c, "d": info_d}, indent=1))
        t_a = f"Same percentile as PDS ({f1(pa)}, midpoint in Polymer aging)"
        t_b = f"Same percentile as PDS with PDS papers excluded ({f1(pb)})"
        t_c = f"Same percentile as Polymer ({f1(info_c['p_mid'])}, midpoint in Polymer aging)"
        t_d = f"Same percentile as Macromolecules ({f1(info_d['p_mid'])}, midpoint in Polymer aging)"
    else:
        t_a = f"与聚合物老化中 PDS 相同百分位的期刊（第 {f1(pa)} 百分位，中点）"
        t_b = f"排除 PDS 论文后与 PDS 相同百分位（第 {f1(pb)} 百分位）"
        t_c = f"与聚合物老化中 Polymer 相同百分位的期刊（第 {f1(info_c['p_mid'])} 百分位，中点）"
        t_d = f"与聚合物老化中 Macromolecules 相同百分位的期刊（第 {f1(info_d['p_mid'])} 百分位，中点）"
    rows = [(row_a, "a", t_a), (row_c, "b", t_c), (row_d, "c", t_d)]
    # Same per-row geometry as the original three-row figure (7.0 x 7.95 in), one row taller,
    # with a wider gap between rows so three-line captions clear the next title.
    row_in, gap_in, bot_in, top_in = 7.95 * (1.0 - 0.018 - 0.014 - 2 * 0.026) / 3.0, 0.36, 0.143, 0.111
    H = bot_in + top_in + 3 * row_in + 2 * gap_in
    fig = plt.figure(figsize=(7.0, H), dpi=600); fig.patch.set_facecolor("white")
    left, width = 0.028, 0.944
    for i, (specs, letter, title) in enumerate(rows):
        yb = (bot_in + (2 - i) * (row_in + gap_in)) / H
        ax = fig.add_axes([left, yb, width, row_in / H])
        aji._draw_cover_panel_wide(ax, fig, en, specs, letter, title, sub_bold=(i > 0))
    out = ROOT / "figures" / ("journal_cards_en.png" if en else "journal_cards.png")
    with plt.rc_context({"savefig.bbox": None, "savefig.pad_inches": 0.0}):
        fig.savefig(out, dpi=600, facecolor="white")
        fig.savefig(out.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(out.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig); print("Wrote", out)


if __name__ == "__main__":
    build(True); build(False)
