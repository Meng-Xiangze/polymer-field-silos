#!/usr/bin/env python3
"""Journal distribution and journal-set overlap across the three field samples.

No API calls. Reads results/works_{field}.csv.

Re-run:
    python analyze_journals.py   # from the repository root
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

import analyze_overlap as ao
from journal_style import OKABE, community_labels, pair_labels_narrow, panel_label, setup_style, thin_spines

ROOT = ao.ROOT
OUT = ao.OUT
FIELD_ORDER = ao.FIELD_ORDER
QUERIES = ao.QUERIES
CHART = ROOT / "figures" / "journal_overlap.png"
PDS_NAME = "Polymer Degradation and Stability"


def load_journals() -> dict[str, list[str]]:
    out = {}
    for f in FIELD_ORDER:
        js = []
        with (OUT / f"works_{f}.csv").open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                name = (row.get("journal") or "").strip() or "(unknown)"
                js.append(name)
        out[f] = js
    return out


def counts(journals_by_field):
    return {f: Counter(js) for f, js in journals_by_field.items()}


def set_of(cnt):
    return {j for j, n in cnt.items() if j != "(unknown)"}


def cosine(a, b) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def weighted_jaccard(a, b) -> float:
    denom = float(np.sum(np.maximum(a, b)))
    if denom == 0:
        return 0.0
    return float(np.sum(np.minimum(a, b)) / denom)


def distribution_vectors(cnts, vocab):
    vecs = {}
    for f, c in cnts.items():
        n = sum(c.values())
        vecs[f] = np.array([(c.get(j, 0) / n) if n else 0.0 for j in vocab], dtype=float)
    return vecs


def metrics_for(cnts):
    sets = {f: set_of(cnts[f]) for f in FIELD_ORDER}
    vocab = sorted(set().union(*sets.values()))
    vecs = distribution_vectors(cnts, vocab)
    pairwise = {}
    for i, a in enumerate(FIELD_ORDER):
        for b in FIELD_ORDER[i + 1 :]:
            inter = sets[a] & sets[b]
            union = sets[a] | sets[b]
            pairwise[f"{a}|{b}"] = {
                "n_a": len(sets[a]),
                "n_b": len(sets[b]),
                "intersection": len(inter),
                "union": len(union),
                "jaccard": (len(inter) / len(union)) if union else 0.0,
                "cosine": cosine(vecs[a], vecs[b]),
                "weighted_jaccard": weighted_jaccard(vecs[a], vecs[b]),
                "shared_journals": sorted(inter, key=lambda j: (-(cnts[a][j] + cnts[b][j]), j)),
            }
    three = sets["aging"] & sets["catalytic"] & sets["battery"]
    return {
        "n_unique": {f: len(sets[f]) for f in FIELD_ORDER},
        "n_papers": {f: sum(cnts[f].values()) for f in FIELD_ORDER},
        "pairwise": pairwise,
        "three_way": {
            "n": len(three),
            "journals": sorted(three, key=lambda j: (-sum(cnts[f][j] for f in FIELD_ORDER), j)),
        },
    }


def drop_pds(cnts):
    out = {}
    for f, c in cnts.items():
        d = Counter({j: n for j, n in c.items() if j != PDS_NAME})
        out[f] = d
    return out


def top_rows(cnts, k=8):
    rows = []
    for f in FIELD_ORDER:
        n = sum(cnts[f].values())
        for j, c in cnts[f].most_common(k):
            rows.append(
                {
                    "field": f,
                    "rank": len([1 for r in rows if r["field"] == f]) + 1,
                    "journal": j,
                    "count": c,
                    "pct": 100.0 * c / n if n else 0.0,
                    "is_pds": j == PDS_NAME,
                }
            )
    return rows


def write_outputs(cnts, all_m, nopds_m):
    # journal_overlap.csv: pairwise + 3-way, with and without PDS
    path = OUT / "journal_overlap.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(
            [
                "scope",
                "pair",
                "n_a",
                "n_b",
                "intersection",
                "union",
                "jaccard",
                "cosine",
                "weighted_jaccard",
                "three_way_n",
                "shared_journals",
            ]
        )
        for scope, m in (("all", all_m), ("excluding_PDS", nopds_m)):
            for i, a in enumerate(FIELD_ORDER):
                for b in FIELD_ORDER[i + 1 :]:
                    p = m["pairwise"][f"{a}|{b}"]
                    wr.writerow(
                        [
                            scope,
                            f"{a}|{b}",
                            p["n_a"],
                            p["n_b"],
                            p["intersection"],
                            p["union"],
                            f"{p['jaccard']:.6f}",
                            f"{p['cosine']:.6f}",
                            f"{p['weighted_jaccard']:.6f}",
                            "",
                            "; ".join(p["shared_journals"][:20]),
                        ]
                    )
            wr.writerow(
                [
                    scope,
                    "aging|catalytic|battery",
                    "",
                    "",
                    m["three_way"]["n"],
                    "",
                    "",
                    "",
                    "",
                    m["three_way"]["n"],
                    "; ".join(m["three_way"]["journals"][:30]),
                ]
            )

    with (OUT / "journal_top.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["field", "rank", "journal", "count", "pct", "is_pds"])
        wr.writeheader()
        for r in top_rows(cnts, 12):
            wr.writerow({**r, "pct": f"{r['pct']:.4f}"})

    summary_path = OUT / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    pds_counts = {f: cnts[f].get(PDS_NAME, 0) for f in FIELD_ORDER}
    pds_pct = {f: (pds_counts[f] / all_m["n_papers"][f] * 100 if all_m["n_papers"][f] else 0) for f in FIELD_ORDER}
    summary["journal_overlap"] = {
        "pds_name": PDS_NAME,
        "pds_counts": pds_counts,
        "pds_pct_of_sample": pds_pct,
        "caveat": (
            "Polymer Degradation and Stability (ISSN 0141-3910) was an explicit seed source "
            "for the traditional-aging collection (full 2020–2026 list pull). The same journal "
            "also naturally appears in the catalytic sample because it publishes chemical-recycling "
            "work. Report both 'all journals' and 'excluding PDS' overlap. Battery was not seeded from PDS."
        ),
        "all": {
            "n_unique": all_m["n_unique"],
            "n_papers": all_m["n_papers"],
            "pairwise": {
                k: {kk: vv for kk, vv in v.items() if kk != "shared_journals"} | {"n_shared_listed": len(v["shared_journals"])}
                for k, v in all_m["pairwise"].items()
            },
            "three_way_n": all_m["three_way"]["n"],
            "three_way_journals": all_m["three_way"]["journals"],
        },
        "excluding_PDS": {
            "n_unique": nopds_m["n_unique"],
            "n_papers": nopds_m["n_papers"],
            "pairwise": {
                k: {kk: vv for kk, vv in v.items() if kk != "shared_journals"} | {"n_shared_listed": len(v["shared_journals"])}
                for k, v in nopds_m["pairwise"].items()
            },
            "three_way_n": nopds_m["three_way"]["n"],
            "three_way_journals": nopds_m["three_way"]["journals"],
        },
        "top_journals": top_rows(cnts, 8),
    }
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {path} and updated summary.json", flush=True)


JOURNAL_ABBREV = {
    "polymer degradation and stability": "Polym. Degrad. Stab.",
    "polymers": "Polymers",
    "chemical engineering journal": "Chem. Eng. J.",
    "acs sustainable chemistry & engineering": "ACS Sustainable Chem. Eng.",
    "angewandte chemie international edition": "Angew. Chem., Int. Ed.",
    "energy storage materials": "Energy Storage Mater.",
    "advanced functional materials": "Adv. Funct. Mater.",
    "advanced materials": "Adv. Mater.",
    "green chemistry": "Green Chem.",
    "nature communications": "Nat. Commun.",
    "advanced energy materials": "Adv. Energy Mater.",
    "journal of the american chemical society": "J. Am. Chem. Soc.",
    "chemsuschem": "ChemSusChem",
    "acs applied materials & interfaces": "ACS Appl. Mater. Interfaces",
    "materials": "Materials",
    "polymer": "Polymer",
    "nano energy": "Nano Energy",
    "construction and building materials": "Constr. Build. Mater.",
    "polymer testing": "Polym. Test.",
    "journal of applied polymer science": "J. Appl. Polym. Sci.",
    "environmental science & technology": "Environ. Sci. Technol.",
    "journal of analytical and applied pyrolysis": "J. Anal. Appl. Pyrolysis",
    "polymer composites": "Polym. Compos.",
    "journal of environmental chemical engineering": "J. Environ. Chem. Eng.",
    "polymer engineering and science": "Polym. Eng. Sci.",
    "fuel": "Fuel",
    "ieee transactions on dielectrics and electrical insulation": "IEEE Trans. Dielectr. Electr. Insul.",
    "acs applied energy materials": "ACS Appl. Energy Mater.",
    "journal of materials chemistry a": "J. Mater. Chem. A",
    "energy & environment materials": "Energy Environ. Mater.",
    "energy & environmental materials": "Energy Environ. Mater.",
    "journal of the electrochemical society": "J. Electrochem. Soc.",
    "journal of power sources": "J. Power Sources",
    "electrochimica acta": "Electrochim. Acta",
    "small": "Small",
    "acs energy letters": "ACS Energy Lett.",
    "macromolecules": "Macromolecules",
    "acs omega": "ACS Omega",
    "acs applied polymer materials": "ACS Appl. Polym. Mater.",
}

def abbrev_journal(name: str) -> str:
    return JOURNAL_ABBREV.get(name.strip().lower(), name)


def plot_journals(cnts, all_m, nopds_m, out_path: Path, english: bool = False):
    setup_style()
    if english:
        labels = list(community_labels(True))
        t_a, t_b = "Journal share: top 8 journals per community by paper count", "Journal overlap"
        xlab_b = ""
        ylab_a = ""
        series_names = ["Jaccard", "Cosine"]
        pair_labs = list(pair_labels_narrow(True))
        pds_short = "PDS"
        cbar_lab = "% of field"
    else:
        labels = list(community_labels(False))
        t_a, t_b = "期刊份额：各社区论文数前 8 的期刊", "期刊集合重合"
        series_names = ["Jaccard", "余弦"]
        pair_labs = list(pair_labels_narrow(False))
        pds_short = "PDS"
        cbar_lab = "占该领域样本 %"

    # Union of top-8 journals per field, PDS first if present, then by total papers
    top_sets = []
    for f in FIELD_ORDER:
        top_sets.extend([j for j, _ in cnts[f].most_common(8)])
    # preserve order: PDS first, then by total count
    seen = []
    for j in top_sets:
        if j not in seen:
            seen.append(j)
    # v2: rows sorted by OpenAlex 2-yr citedness (highest at top), value appended to each label.
    import csv as _csv
    _cit = {}
    _p = ROOT / "results" / "journal_impact_by_journal.csv"
    if _p.exists():
        for _r in _csv.DictReader(open(_p, encoding="utf-8")):
            try:
                _cit[_r["journal"].strip()] = float(_r["openalex_2yr_mean_citedness"])
            except (TypeError, ValueError):
                pass
    seen.sort(key=lambda j: (-_cit.get(j.strip(), -1.0), -sum(cnts[f][j] for f in FIELD_ORDER), j))

    mat = np.array(
        [
            [100.0 * cnts[f][j] / all_m["n_papers"][f] if all_m["n_papers"][f] else 0.0 for f in FIELD_ORDER]
            for j in seen
        ]
    )

    fig = plt.figure(figsize=(7.2, 4.35), dpi=600)
    fig.patch.set_facecolor("white")

    # Shared vertical band so panels a and b have identical top/bottom edges.
    y0, h = 0.20, 0.68
    ax_a = fig.add_axes([0.27, y0, 0.30, h])
    cax = fig.add_axes([0.578, y0, 0.012, h])
    cmap = LinearSegmentedColormap.from_list("seq", ["#FFFFFF", "#DEEBF7", "#9ECAE1", "#3182BD", "#08519C"])
    im = ax_a.imshow(mat, aspect="auto", cmap=cmap, vmin=0, vmax=max(10, float(mat.max())))
    ax_a.set_xticks(range(3), labels)
    for lab in ax_a.get_xticklabels():
        lab.set_linespacing(0.95)
    ylabels = [abbrev_journal(j) + (f" ({_cit[j.strip()]:.1f})" if j.strip() in _cit else "") for j in seen]
    ax_a.set_yticks(range(len(seen)), ylabels)
    ax_a.tick_params(length=0, labelsize=6.5)
    ax_a.yaxis.set_tick_params(labelsize=6.2)
    for spine in ax_a.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.5)
        spine.set_color("#CCCCCC")
    vmax = max(10, float(mat.max()))
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            if val < 1.0:
                ax_a.text(j, i, "·", ha="center", va="center", fontsize=6, color="#BBBBBB")
            else:
                color = "white" if val >= vmax * 0.62 else "#1a1a1a"
                ax_a.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=6.5, color=color)
    # v2: no white separator line (it occluded cells); rows are sorted by citedness.
    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("%", fontsize=7)
    cbar.ax.tick_params(labelsize=6.5, width=0.5, length=2)
    cbar.outline.set_linewidth(0.5)
    # Align panel a with the left edge of the y-tick labels (not the figure corner).
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    lefts = [lab.get_window_extent(renderer).x0 for lab in ax_a.get_yticklabels() if lab.get_text()]
    x_a = ax_a.transAxes.inverted().transform((min(lefts), 0))[0] if lefts else 0.0
    panel_label(ax_a, "a", t_a, x=x_a, y=1.04)

    # panel b: grouped bars
    ax_b = fig.add_axes([0.70, y0, 0.26, h])
    pair_keys = ["aging|catalytic", "aging|battery", "catalytic|battery"]
    jacc_all = [all_m["pairwise"][k]["jaccard"] * 100 for k in pair_keys]
    cos_all = [all_m["pairwise"][k]["cosine"] * 100 for k in pair_keys]
    jacc_ex = [nopds_m["pairwise"][k]["jaccard"] * 100 for k in pair_keys]
    cos_ex = [nopds_m["pairwise"][k]["cosine"] * 100 for k in pair_keys]
    x = np.arange(3)
    width = 0.18
    series = [
        (jacc_all, series_names[0], OKABE["blue"]),
        (cos_all, series_names[1], OKABE["sky"]),
    ]
    for i, (vals, lab, color) in enumerate(series):
        ax_b.bar(x + (i - 0.5) * width, vals, width=width * 0.92, color=color, edgecolor="none", label=lab, zorder=2)
    from journal_style import pair_labels as _pl
    ax_b.set_xticks(x, pair_labs if english else list(_pl(False)), fontsize=5.8 if english else 6.2)
    for lab in ax_b.get_xticklabels():
        lab.set_linespacing(0.90 if english else 1.05)
    ax_b.set_ylabel("%" if english else "%", fontsize=8)
    ax_b.set_ylim(0, max(100, max(cos_all + jacc_all) * 1.15))
    # cosine can be high because of PDS; let it auto but cap nicely
    ymax = max(cos_all + jacc_all)
    ax_b.set_ylim(0, min(100, max(40, ymax * 1.25)))
    ax_b.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0)
    ax_b.set_axisbelow(True)
    thin_spines(ax_b)
    # Legend lives inside the axes (space above the shorter bar groups) so it
    # does not push panel b down and break the shared top edge.
    ax_b.legend(fontsize=6, loc="upper right", frameon=False, handlelength=1.0, borderpad=0.2)
    # Same axes-relative header baseline as panel a (axes share y0 and h).
    panel_label(ax_b, "b", t_b, x=-0.22, y=1.04)

    fig.savefig(out_path, dpi=600, facecolor="white")
    fig.savefig(out_path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out_path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print(f"Wrote chart: {out_path}", flush=True)


def main() -> int:
    journals = load_journals()
    cnts = counts(journals)
    all_m = metrics_for(cnts)
    nopds = drop_pds(cnts)
    nopds_m = metrics_for(nopds)

    print("Unique journals:", all_m["n_unique"])
    print("PDS counts:", {f: cnts[f].get(PDS_NAME, 0) for f in FIELD_ORDER})
    print("ALL pairwise:")
    for k, p in all_m["pairwise"].items():
        print(f"  {k}: inter={p['intersection']}  J={p['jaccard']:.3f}  cos={p['cosine']:.3f}  wJ={p['weighted_jaccard']:.3f}")
    print("3-way journals", all_m["three_way"]["n"], all_m["three_way"]["journals"])
    print("EXCL PDS pairwise:")
    for k, p in nopds_m["pairwise"].items():
        print(f"  {k}: inter={p['intersection']}  J={p['jaccard']:.3f}  cos={p['cosine']:.3f}  wJ={p['weighted_jaccard']:.3f}")
    print("3-way excl PDS", nopds_m["three_way"]["n"], nopds_m["three_way"]["journals"])

    write_outputs(cnts, all_m, nopds_m)
    plot_journals(cnts, all_m, nopds_m, CHART, english=False)
    plot_journals(cnts, all_m, nopds_m, ROOT / "figures" / "journal_overlap_en.png", english=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
