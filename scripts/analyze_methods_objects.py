#!/usr/bin/env python3
"""
Method and research-object overlap across the three polymer-field samples.

Uses only already-cached OpenAlex records (title + reconstructed abstract).
Topics/concepts/keywords were not stored in the original API `select=` and
are therefore not used. No extra API calls.

Re-run:
    python analyze_methods_objects.py   # from the repository root
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

import analyze_overlap as ao
from journal_style import (
    FIELD_COLORS,
    OKABE,
    community_labels,
    pair_labels,
    panel_label,
    setup_style,
    thin_spines,
)

ROOT = ao.ROOT
OUT = ao.OUT
FIELD_ORDER = ao.FIELD_ORDER
QUERIES = ao.QUERIES
CHART = ROOT / "figures" / "method_object_overlap.png"

# ---------------------------------------------------------------------------
# Transparent taxonomies (regex on title + abstract, case-insensitive)
# ---------------------------------------------------------------------------
# Each item: id, label_zh, label_en, category, patterns (list of regex strings).
# Patterns are designed to avoid common false positives (bare PE/PP/PS/MD/CV/AI/TG).

METHODS = [
    # Experimental characterization
    ("ftir", "FTIR", "FTIR / ATR-FTIR", "experimental",
     [r"\bATR-?FTIR\b", r"\bFT-?IR\b", r"\bFTIR\b", r"fourier[ -]?transform infrar"]),
    ("raman", "Raman", "Raman spectroscopy", "experimental",
     [r"\braman spectroscop", r"\braman scatter", r"\braman spectrum", r"\bmicro-?raman\b"]),
    ("xps", "XPS", "XPS", "experimental",
     [r"\bXPS\b", r"x-ray photoelectron"]),
    ("nmr", "NMR", "NMR", "experimental",
     [r"\bNMR\b", r"nuclear magnetic resonance", r"\b[1-9]?H[ -]NMR\b", r"\b13C[ -]NMR\b"]),
    ("xrd", "XRD/SAXS", "XRD / WAXS / SAXS", "experimental",
     [r"\bXRD\b", r"\bWAX[DS]\b", r"\bSAX[DS]\b", r"x-ray diffraction", r"wide[ -]angle x-ray", r"small[ -]angle x-ray"]),
    ("microscopy", "SEM/TEM/AFM", "SEM / TEM / AFM", "experimental",
     [r"\bSEM\b", r"\bTEM\b", r"\bAFM\b", r"\bFE-?SEM\b", r"\bHRTEM\b", r"\bSTEM\b",
      r"scanning electron microscop", r"transmission electron microscop", r"atomic force microscop"]),
    ("dsc", "DSC", "DSC", "experimental",
     [r"\bDSC\b", r"differential scanning calorimetr"]),
    ("tga", "TGA", "TGA / TG-DTG", "experimental",
     [r"\bTGA\b", r"\bDTG\b", r"\bTG-DTG\b", r"thermogravimetr"]),
    ("gpc", "GPC/SEC", "GPC / SEC", "experimental",
     [r"\bGPC\b", r"\bSEC\b", r"gel permeation chromatograph", r"size[ -]exclusion chromatograph"]),
    ("dma", "DMA/流变", "DMA / rheology", "experimental",
     [r"\bDMA\b", r"dynamic mechanical", r"\brheolog", r"\brheometr"]),
    ("ms", "GC/LC-MS", "GC-MS / Py-GC-MS / LC-MS / HPLC", "experimental",
     [r"\bPy-?GC-?MS\b", r"\bGC-?MS\b", r"\bLC-?MS\b", r"\bHPLC\b", r"\bUHPLC\b",
      r"gas chromatograph", r"liquid chromatograph"]),
    ("uvvis", "UV-Vis", "UV-Vis", "experimental",
     [r"\bUV-?Vis\b", r"\bUV/Vis\b", r"ultraviolet[ -]visible"]),
    ("epr", "EPR/ESR", "EPR / ESR", "experimental",
     [r"\bEPR\b", r"\bESR\b", r"electron paramagnetic", r"electron spin resonance"]),
    ("mechanical", "力学测试", "Mechanical / tensile testing", "experimental",
     [r"tensile (?:test|strength|modulus|propert)", r"mechanical (?:test|propert|strength)",
      r"elongation at break", r"young['’]?s modulus", r"stress[ -]strain"]),
    ("electrochem", "电化学", "Electrochemical (EIS / CV / cycling)", "experimental",
     [r"\bEIS\b", r"electrochemical impedance", r"cyclic voltammetr",
      r"galvanostatic", r"charge[–\-]?discharge", r"\bGITT\b", r"\bCV curves?\b",
      r"\belectrochemical\b", r"ionic conduct",
      r"\bcycling (?:performance|stability|life|test|behavior|behaviour)"]),
    # Broad computational / simulation / modeling
    ("dft", "DFT/量子化学", "DFT / quantum chemistry", "computational",
     [r"\bDFT\b", r"\bTD-?DFT\b", r"\bab initio\b", r"density functional",
      r"quantum chem", r"\bDFT-?D\d\b", r"\bB3LYP\b", r"\bPBE0\b"]),
    ("md", "分子动力学", "Molecular dynamics (MD / ReaxFF)", "computational",
     [r"molecular dynamics", r"\bReaxFF\b", r"reactive MD", r"\bAIMD\b",
      r"\bMD simulation", r"\bMD stud"]),
    ("mc", "Monte Carlo", "Monte Carlo / kMC", "computational",
     [r"monte carlo", r"\bkMC\b", r"kinetic monte carlo"]),
    ("ml", "机器学习", "Machine learning / AI / neural nets", "computational",
     [r"machine learning", r"deep learning", r"neural network", r"\bgraph neural",
      r"\brandom forest", r"\bsupport vector", r"\bXGBoost\b", r"\bartificial intelligence"]),
    ("kinetic", "动力学/连续介质模型", "Kinetic / continuum / FEM / phase-field / multiscale", "computational",
     [r"kinetic model", r"microkinetic", r"\barrhenius\b", r"finite[ -]element",
      r"\bFEM\b", r"phase[ -]field", r"multiscale model", r"continuum model"]),
]

OBJECTS = [
    # Polymer backbones / families
    ("polyolefin", "聚烯烃 (PE/PP)", "Polyolefins (PE / PP)", "backbone",
     [r"polyethylene", r"polypropylene", r"polyolefin", r"\bHDPE\b", r"\bLDPE\b",
      r"\bLLDPE\b", r"\bUHMWPE\b", r"\bXLPE\b", r"\biPP\b", r"\bPP matrix"]),
    ("polyester", "聚酯 (PET/PLA/PCL)", "Polyesters (PET / PLA / PCL)", "backbone",
     [r"polyethylene terephthalate", r"poly\(ethylene terephthalate\)", r"\bPET\b",
      r"polylactide", r"poly\(lactic acid\)", r"\bPLA\b", r"polycaprolactone",
      r"\bPCL\b", r"polyester"]),
    ("polyether", "聚醚 (PEO/PEG)", "Polyethers (PEO / PEG)", "backbone",
     [r"poly\(ethylene oxide\)", r"polyethylene oxide", r"\bPEO\b",
      r"poly\(ethylene glycol\)", r"polyethylene glycol", r"\bPEG\b"]),
    ("pu_pa_pi", "聚氨酯/酰胺/酰亚胺", "Polyurethanes / polyamides / polyimides", "backbone",
     [r"polyurethane", r"\bPU\b", r"polyamide", r"\bnylon\b", r"polyimide"]),
    ("fluoro", "含氟聚合物 (PVDF/PTFE)", "Fluoropolymers (PVDF / PTFE)", "backbone",
     [r"\bPVDF\b", r"polyvinylidene", r"poly\(vinylidene fluoride\)", r"\bPTFE\b",
      r"polytetrafluoroethylene", r"fluoropolymer"]),
    ("ps", "聚苯乙烯 (PS)", "Polystyrene (PS)", "backbone",
     [r"polystyrene", r"poly\(styrene\)", r"\bHIPS\b", r"\bPS (?:film|waste|plastic|sample|matrix|foam|bead)"]),
    ("epoxy_acryl", "环氧/丙烯酸/PMMA/PAN", "Epoxy / acrylates / PMMA / PAN", "backbone",
     [r"\bepoxy\b", r"\bPMMA\b", r"poly\(methyl methacrylate\)", r"polymethyl methacrylate",
      r"polyacrylonitrile", r"\bPAN\b", r"acrylate", r"\bacrylic\b"]),
    # Core physicochemical elements
    ("scission", "链断裂 / 键断裂", "Chain scission / bond cleavage", "physicochem",
     [r"chain scission", r"bond cleav", r"c[–\-]?c (?:bond )?(?:cleav|scission|break)",
      r"c[–\-]?o (?:bond )?(?:cleav|scission|break)", r"chain cleavage", r"backbone scission"]),
    ("crosslink", "交联 / 凝胶化", "Crosslinking / gelation", "physicochem",
     [r"cross-?link", r"\bgelation\b", r"\bgel fraction", r"\bgel content"]),
    ("radicals", "自由基 / 过氧化 / 氧化", "Free radicals / peroxyl / ROS / oxidation", "physicochem",
     [r"free radical", r"\bperoxyl\b", r"hydroperoxide", r"\bROS\b", r"reactive oxygen",
      r"photo-?oxidat", r"thermo-?oxidat", r"thermal-oxidat", r"oxidative degradation",
      r"\boxidation of", r"oxidative ageing", r"oxidative aging"]),
    ("hydrolysis", "水解 / 解聚", "Hydrolysis / depolymerization", "physicochem",
     [r"\bhydrolysis\b", r"\bhydrolytic\b", r"depolymeri[sz]"]),
    ("structure", "结晶/无定形/Tg/链运动/扩散", "Crystallinity / Tg / mobility / diffusion", "physicochem",
     [r"crystalline", r"crystallinity", r"amorphous", r"\bT_?g\b", r"glass transition",
      r"chain mobility", r"segmental motion", r"\bdiffusion\b", r"free volume"]),
    ("thermal_stab", "热稳定性 / 热分解", "Thermal stability / decomposition", "physicochem",
     [r"thermal stabi", r"thermal decompos", r"thermal degrad", r"heat stabi"]),
    ("interface", "界面 / 表面化学", "Interface / surface chemistry / SEI", "physicochem",
     [r"\binterfacial\b", r"\binterface\b", r"surface chem", r"surface oxid",
      r"\bSEI\b", r"solid electrolyte interphase"]),
]


def _compile(items):
    out = []
    for _id, zh, en, cat, pats in items:
        rx = re.compile("|".join(f"(?:{p})" for p in pats), re.I)
        out.append({"id": _id, "label_zh": zh, "label_en": en, "category": cat, "regex": rx, "patterns": pats})
    return out


METHODS_C = _compile(METHODS)
OBJECTS_C = _compile(OBJECTS)

# Primary analysis searches reconstructed abstracts only. Titles are excluded
# because the corpus itself was defined by title terms, and title matching
# would partly reproduce the selection rules (circularity).
DENOMINATOR_LABEL = (
    "papers with a non-empty reconstructed OpenAlex abstract; "
    "keyword matching on abstracts only (titles excluded to avoid circularity "
    "with title-based corpus selection)"
)
PRESENCE_RULE = "prevalence >= 5% or count >= 3 (on the abstract-available subset)"


def make_sample_row(openalex_id: str, title: str | None, abstract: str | None) -> dict:
    title = title or ""
    abstract = abstract or ""
    return {
        "openalex_id": openalex_id,
        "title": title,
        "abstract": abstract,
        "has_abstract": bool(abstract.strip()),
        "text_all": f"{title}\n{abstract}".strip(),
        "text_abstract": abstract,
    }


def reconstruct_abstract(inv) -> str:
    if not inv:
        return ""
    try:
        length = max(p for positions in inv.values() for p in positions) + 1
    except ValueError:
        return ""
    words = [""] * length
    for word, positions in inv.items():
        for pos in positions:
            if 0 <= pos < length:
                words[pos] = word
    return " ".join(words)


def load_sample_texts() -> dict[str, list[dict]]:
    works = ao.load_all_works()
    samples: dict[str, list[dict]] = {f: [] for f in FIELD_ORDER}
    for f in FIELD_ORDER:
        with (OUT / f"works_{f}.csv").open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                w = works.get(row["openalex_id"]) or {}
                title = row.get("title") or w.get("display_name") or ""
                abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
                samples[f].append(make_sample_row(row["openalex_id"], title, abstract))
    return samples


def coverage(samples):
    out = {}
    for f, rows in samples.items():
        n = len(rows)
        n_abs = sum(1 for r in rows if r["has_abstract"])
        out[f] = {"n_papers": n, "n_with_abstract": n_abs, "frac_with_abstract": n_abs / n if n else 0.0}
    return out


def detect(text: str, compiled) -> list[str]:
    if not text.strip():
        return []
    return [item["id"] for item in compiled if item["regex"].search(text)]


def prevalence_table(samples, compiled, use_abstract_subset=True):
    """Return dict field -> {id: {count, n, prevalence}} and paper-level hits."""
    stats = {f: {} for f in FIELD_ORDER}
    hits = {f: [] for f in FIELD_ORDER}
    for f, rows in samples.items():
        if use_abstract_subset:
            pool = [r for r in rows if r["has_abstract"]]
        else:
            pool = rows
        n = len(pool)
        counts = defaultdict(int)
        for r in pool:
            if use_abstract_subset:
                text_to_search = r.get("text_abstract") or r.get("abstract") or ""
            else:
                text_to_search = r.get("text_all") or f"{r.get('title') or ''}\n{r.get('abstract') or ''}"
            found = detect(text_to_search, compiled)
            hits[f].append((r["openalex_id"], found))
            for i in set(found):
                counts[i] += 1
        for item in compiled:
            c = counts.get(item["id"], 0)
            stats[f][item["id"]] = {"count": c, "n": n, "prevalence": (c / n) if n else 0.0}
    return stats, hits


def vec(stats, compiled, field):
    return np.array([stats[field][item["id"]]["prevalence"] for item in compiled], dtype=float)


def cosine(a, b) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def weighted_jaccard(a, b) -> float:
    """Ruzicka similarity: sum(min)/sum(max) on non-negative vectors."""
    denom = float(np.sum(np.maximum(a, b)))
    if denom == 0:
        return 0.0
    return float(np.sum(np.minimum(a, b)) / denom)


def present_ids(stats, compiled, field, min_frac=0.05, min_count=3):
    ids = []
    for item in compiled:
        st = stats[field][item["id"]]
        if st["prevalence"] >= min_frac or st["count"] >= min_count:
            ids.append(item["id"])
    return set(ids)


def pairwise_metrics(stats, compiled, min_frac=0.05, min_count=3):
    out = {}
    present = {f: present_ids(stats, compiled, f, min_frac, min_count) for f in FIELD_ORDER}
    for i, a in enumerate(FIELD_ORDER):
        for b in FIELD_ORDER[i + 1 :]:
            va, vb = vec(stats, compiled, a), vec(stats, compiled, b)
            inter = present[a] & present[b]
            union = present[a] | present[b]
            out[f"{a}|{b}"] = {
                "cosine": cosine(va, vb),
                "weighted_jaccard": weighted_jaccard(va, vb),
                "n_shared_present": len(inter),
                "n_union_present": len(union),
                "set_jaccard": (len(inter) / len(union)) if union else 0.0,
                "shared_ids": sorted(inter),
            }
    three = present["aging"] & present["catalytic"] & present["battery"]
    any2 = (
        (present["aging"] & present["catalytic"])
        | (present["aging"] & present["battery"])
        | (present["catalytic"] & present["battery"])
    )
    out["three_way"] = {
        "n_shared_present": len(three),
        "shared_ids": sorted(three),
        "n_shared_by_at_least_two": len(any2),
        "shared_by_at_least_two_ids": sorted(any2),
        "present_counts": {f: len(present[f]) for f in FIELD_ORDER},
    }
    return out, present


def write_long_csv(path: Path, stats, compiled, coverage_info, kind: str):
    with path.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(
            [
                "kind",
                "item_id",
                "label_zh",
                "label_en",
                "category",
                "field",
                "count",
                "n_papers_in_denominator",
                "prevalence",
                "denominator",
            ]
        )
        for item in compiled:
            for f in FIELD_ORDER:
                st = stats[f][item["id"]]
                wr.writerow(
                    [
                        kind,
                        item["id"],
                        item["label_zh"],
                        item["label_en"],
                        item["category"],
                        f,
                        st["count"],
                        st["n"],
                        f"{st['prevalence']:.6f}",
                        "papers_with_nonempty_abstract",
                    ]
                )


def write_overlap_csv(path: Path, metrics, compiled, kind: str):
    id2zh = {it["id"]: it["label_zh"] for it in compiled}
    with path.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(
            [
                "kind",
                "pair",
                "cosine",
                "weighted_jaccard",
                "set_jaccard",
                "n_shared_present",
                "n_union_present",
                "shared_ids",
                "shared_labels_zh",
            ]
        )
        for i, a in enumerate(FIELD_ORDER):
            for b in FIELD_ORDER[i + 1 :]:
                m = metrics[f"{a}|{b}"]
                wr.writerow(
                    [
                        kind,
                        f"{a}|{b}",
                        f"{m['cosine']:.6f}",
                        f"{m['weighted_jaccard']:.6f}",
                        f"{m['set_jaccard']:.6f}",
                        m["n_shared_present"],
                        m["n_union_present"],
                        ";".join(m["shared_ids"]),
                        ";".join(id2zh[i] for i in m["shared_ids"]),
                    ]
                )
        tw = metrics["three_way"]
        wr.writerow(
            [
                kind,
                "aging|catalytic|battery",
                "",
                "",
                "",
                tw["n_shared_present"],
                "",
                ";".join(tw["shared_ids"]),
                ";".join(id2zh[i] for i in tw["shared_ids"]),
            ]
        )


# ---------------------------------------------------------------------------
# Figure
# ---------------------------------------------------------------------------

def _draw_method_object_figure(summary_ao, method_metrics, object_metrics, method_stats, object_stats, out_path, english=False):
    setup_style()
    if english:
        field_labels = list(community_labels(True))
        short_pair = list(pair_labels(True))
        series_names = ["Method cosine", "Object cosine", "PI overlap", "Cross-citation"]
        ylab_a = "Similarity / overlap (%)"
        title_b, title_c = "Method prevalence", "Object / element prevalence"
        label_key = "label_en"
        letter_off_b, letter_off_c = -0.55, -0.55
    else:
        field_labels = list(community_labels(False))
        short_pair = list(pair_labels(False))
        series_names = ["方法余弦", "对象余弦", "PI 重合率", "互引率"]
        ylab_a = "相似度 / 重合率（%）"
        title_b, title_c = "方法出现率", "研究对象 / 物化要素出现率"
        label_key = "label_zh"
        letter_off_b, letter_off_c = -0.55, -0.55

    pair_keys = ["aging|catalytic", "aging|battery", "catalytic|battery"]
    cite = summary_ao["cross_citation"]
    pi = summary_ao["pairwise_pi"]

    def mean_cite(a, b):
        return 0.5 * (cite[a][b]["paper_frac"] + cite[b][a]["paper_frac"])

    pi_vals = [pi[k]["pct_of_smaller"] / 100.0 for k in pair_keys]
    cite_vals = [
        mean_cite("aging", "catalytic"),
        mean_cite("aging", "battery"),
        mean_cite("catalytic", "battery"),
    ]
    meth_cos = [method_metrics[k]["cosine"] for k in pair_keys]
    obj_cos = [object_metrics[k]["cosine"] for k in pair_keys]

    fig = plt.figure(figsize=(7.2, 8.6), dpi=600)
    fig.patch.set_facecolor("white")

    ax_a = fig.add_axes([0.11, 0.80, 0.84, 0.145])
    x = np.arange(len(pair_keys))
    width = 0.18
    series = [
        (meth_cos, series_names[0], OKABE["blue"]),
        (obj_cos, series_names[1], OKABE["green"]),
        (pi_vals, series_names[2], OKABE["vermillion"]),
        (cite_vals, series_names[3], OKABE["orange"]),
    ]
    for i, (vals, lab, color) in enumerate(series):
        ax_a.bar(
            x + (i - 1.5) * width,
            [v * 100 for v in vals],
            width=width * 0.92,
            color=color,
            edgecolor="none",
            label=lab,
            zorder=2,
        )
    ax_a.set_xticks(x, short_pair, fontsize=7)
    for lab in ax_a.get_xticklabels():
        lab.set_linespacing(0.95)
    ax_a.set_ylabel(ylab_a)
    ax_a.set_ylim(0, 100)
    ax_a.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax_a.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0)
    ax_a.set_axisbelow(True)
    thin_spines(ax_a)
    ax_a.legend(ncol=4, loc="upper right", bbox_to_anchor=(1.0, 1.22), columnspacing=1.0, handlelength=1.2)
    panel_label(ax_a, "a", x=-0.10, y=1.18)

    def ordered_items(compiled, stats):
        seen = []
        for it in compiled:
            if it["category"] not in seen:
                seen.append(it["category"])
        rows = []
        cuts = []
        acc = 0
        for cat in seen:
            items = [it for it in compiled if it["category"] == cat]
            items = sorted(items, key=lambda it: -np.mean([stats[f][it["id"]]["prevalence"] for f in FIELD_ORDER]))
            rows.extend(items)
            acc += len(items)
            cuts.append(acc - 0.5)
        return rows, cuts[:-1]

    rows_b, cuts_b = ordered_items(METHODS_C, method_stats)
    rows_c, cuts_c = ordered_items(OBJECTS_C, object_stats)
    mat_b = np.array([[method_stats[f][it["id"]]["prevalence"] * 100 for f in FIELD_ORDER] for it in rows_b])
    mat_c = np.array([[object_stats[f][it["id"]]["prevalence"] * 100 for f in FIELD_ORDER] for it in rows_c])
    vmax = max(70, float(max(mat_b.max(), mat_c.max())))
    cmap = LinearSegmentedColormap.from_list("seq", ["#FFFFFF", "#DEEBF7", "#9ECAE1", "#3182BD", "#08519C"])

    # Stacked heatmaps so long y-labels do not collide; one shared colorbar.
    ax_b = fig.add_axes([0.26, 0.42, 0.60, 0.30])
    ax_c = fig.add_axes([0.26, 0.08, 0.60, 0.27])
    cax = fig.add_axes([0.88, 0.08, 0.015, 0.64])

    def draw_heat(ax, mat, rows, cuts, letter, title):
        im = ax.imshow(mat, aspect="auto", cmap=cmap, vmin=0, vmax=vmax)
        ax.set_xticks(range(3), field_labels)
        ax.set_yticks(range(len(rows)), [it[label_key] for it in rows])
        ax.tick_params(length=0, labelsize=7)
        for lab in ax.get_xticklabels():
            lab.set_linespacing(0.95)
            lab.set_fontsize(6.8)
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_linewidth(0.5)
            spine.set_color("#CCCCCC")
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                val = mat[i, j]
                if val < 0.5:
                    ax.text(j, i, "·", ha="center", va="center", fontsize=6.5, color="#BBBBBB")
                else:
                    color = "white" if val >= vmax * 0.62 else "#1a1a1a"
                    ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=7, color=color)
        for y in cuts:
            ax.axhline(y, color="white", linewidth=2.0, zorder=3)
        panel_label(ax, letter, x=-0.40, y=1.04)
        ax.set_title(title, loc="center", fontsize=8, pad=6)
        return im

    im = draw_heat(ax_b, mat_b, rows_b, cuts_b, "b", title_b)
    draw_heat(ax_c, mat_c, rows_c, cuts_c, "c", title_c)
    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("%", fontsize=7)
    cbar.ax.tick_params(labelsize=6.5, width=0.5, length=2)
    cbar.outline.set_linewidth(0.5)

    fig.savefig(out_path, dpi=600, facecolor="white")
    fig.savefig(out_path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out_path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print(f"Wrote chart: {out_path} (+ .pdf, .svg)", flush=True)


def plot_method_object(summary_ao, method_metrics, object_metrics, method_stats, object_stats, cov, out_path: Path):
    _draw_method_object_figure(summary_ao, method_metrics, object_metrics, method_stats, object_stats, out_path, english=False)


def plot_method_object_en(summary_ao, method_metrics, object_metrics, method_stats, object_stats, out_path: Path):
    _draw_method_object_figure(summary_ao, method_metrics, object_metrics, method_stats, object_stats, out_path, english=True)


def samples_from_works(trimmed: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Build sample rows from a frozen OpenAlex works snapshot (offline path)."""
    samples: dict[str, list[dict]] = {f: [] for f in FIELD_ORDER}
    for f in FIELD_ORDER:
        for w in trimmed[f]:
            wid = w.get("id") or ""
            if isinstance(wid, str) and "/" in wid:
                wid = wid.rsplit("/", 1)[-1]
            title = w.get("title") or w.get("display_name") or ""
            abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
            samples[f].append(make_sample_row(wid, title, abstract))
    return samples


def write_taxonomies(path: Path | None = None) -> None:
    path = path or (OUT / "taxonomies.json")
    tax = {
        "denominator": DENOMINATOR_LABEL,
        "presence_rule": "an item is 'present' in a field if " + PRESENCE_RULE,
        "methods": [{"id": m[0], "label_zh": m[1], "label_en": m[2], "category": m[3], "patterns": m[4]} for m in METHODS],
        "objects": [{"id": m[0], "label_zh": m[1], "label_en": m[2], "category": m[3], "patterns": m[4]} for m in OBJECTS],
    }
    path.write_text(json.dumps(tax, ensure_ascii=False, indent=2), encoding="utf-8")


def update_summary_methods_objects(
    cov,
    method_metrics,
    object_metrics,
    method_stats,
    object_stats,
    method_stats_all=None,
    object_stats_all=None,
    summary_path: Path | None = None,
) -> dict:
    """Merge abstract-only method/object metrics into results/summary.json.

    Called by both analyze_methods_objects.main() and reproduce_offline.py so
    summary.json stays 100% consistent with the CSVs written in the same run.
    """
    summary_path = summary_path or (OUT / "summary.json")
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    summary["abstract_coverage"] = cov
    pairwise_keys = ["aging|catalytic", "aging|battery", "catalytic|battery"]
    summary["method_overlap"] = {
        "denominator": DENOMINATOR_LABEL,
        "presence_rule": PRESENCE_RULE,
        "pairwise": {k: method_metrics[k] for k in pairwise_keys},
        "three_way": method_metrics["three_way"],
        "prevalence": {f: {i: method_stats[f][i] for i in method_stats[f]} for f in FIELD_ORDER},
    }
    summary["object_element_overlap"] = {
        "denominator": DENOMINATOR_LABEL,
        "presence_rule": PRESENCE_RULE,
        "pairwise": {k: object_metrics[k] for k in pairwise_keys},
        "three_way": object_metrics["three_way"],
        "prevalence": {f: {i: object_stats[f][i] for i in object_stats[f]} for f in FIELD_ORDER},
    }
    if method_stats_all is not None and object_stats_all is not None:
        mm_all, _ = pairwise_metrics(method_stats_all, METHODS_C)
        om_all, _ = pairwise_metrics(object_stats_all, OBJECTS_C)
        summary["sensitivity_all_papers_including_title_only"] = {
            "denominator": "all papers; title+abstract searched (sensitivity only, not the primary result)",
            "method_cosine": {k: mm_all[k]["cosine"] for k in pairwise_keys},
            "object_cosine": {k: om_all[k]["cosine"] for k in pairwise_keys},
        }
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {summary_path}", flush=True)
    return summary


def main() -> int:
    print("Loading sample texts from cache…", flush=True)
    samples = load_sample_texts()
    cov = coverage(samples)
    print("Abstract coverage:", {f: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()} for f, d in cov.items()}, flush=True)

    # Primary: papers with a non-empty abstract (fairer given uneven coverage)
    method_stats, _ = prevalence_table(samples, METHODS_C, use_abstract_subset=True)
    object_stats, _ = prevalence_table(samples, OBJECTS_C, use_abstract_subset=True)
    method_stats_all, _ = prevalence_table(samples, METHODS_C, use_abstract_subset=False)
    object_stats_all, _ = prevalence_table(samples, OBJECTS_C, use_abstract_subset=False)

    method_metrics, method_present = pairwise_metrics(method_stats, METHODS_C)
    object_metrics, object_present = pairwise_metrics(object_stats, OBJECTS_C)

    write_long_csv(OUT / "method_prevalence.csv", method_stats, METHODS_C, cov, "method")
    write_long_csv(OUT / "object_element_prevalence.csv", object_stats, OBJECTS_C, cov, "object")
    write_overlap_csv(OUT / "method_overlap.csv", method_metrics, METHODS_C, "method")
    write_overlap_csv(OUT / "object_element_overlap.csv", object_metrics, OBJECTS_C, "object")

    write_taxonomies()

    # Print headline numbers
    def show(kind, metrics, compiled, stats):
        print(f"\n==== {kind} ====")
        for k in ["aging|catalytic", "aging|battery", "catalytic|battery"]:
            m = metrics[k]
            print(f"  {k}: cosine={m['cosine']:.3f}  wJaccard={m['weighted_jaccard']:.3f}  "
                  f"setJ={m['set_jaccard']:.3f}  shared={m['n_shared_present']}/{m['n_union_present']}")
        tw = metrics["three_way"]
        id2zh = {it["id"]: it["label_zh"] for it in compiled}
        print(f"  3-way shared: {tw['n_shared_present']}  -> " + ", ".join(id2zh[i] for i in tw["shared_ids"]))
        print(f"  shared by ≥2 fields: {tw['n_shared_by_at_least_two']}  -> " + ", ".join(id2zh[i] for i in tw["shared_by_at_least_two_ids"]))
        print("  present per field", tw["present_counts"])
        # top items
        for f in FIELD_ORDER:
            top = sorted(compiled, key=lambda it: -stats[f][it["id"]]["prevalence"])[:6]
            print(f"  top {f}: " + ", ".join(f"{it['label_zh']} {100*stats[f][it['id']]['prevalence']:.0f}%" for it in top))

    show("METHODS", method_metrics, METHODS_C, method_stats)
    show("OBJECTS", object_metrics, OBJECTS_C, object_stats)

    summary = update_summary_methods_objects(
        cov,
        method_metrics,
        object_metrics,
        method_stats,
        object_stats,
        method_stats_all=method_stats_all,
        object_stats_all=object_stats_all,
    )

    # Load PI / citation with remapped keys if needed
    if "pairwise_pi" not in summary:
        raise RuntimeError("summary.json missing pairwise_pi")
    plot_method_object(summary, method_metrics, object_metrics, method_stats, object_stats, cov, CHART)
    plot_method_object_en(
        summary, method_metrics, object_metrics, method_stats, object_stats,
        ROOT / "figures" / "method_object_overlap_en.png",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
