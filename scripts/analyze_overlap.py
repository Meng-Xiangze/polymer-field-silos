#!/usr/bin/env python3
"""
Bibliometric sampling analysis (2020–2026):
author overlap and cross-citation among three adjacent polymer fields.

Re-run (uses on-disk caches; optional OpenAlex hydration if budget remains):
    python analyze_overlap.py   # from the repository root

Primary source: OpenAlex Works API (https://api.openalex.org/works).
Author identifiers, last/corresponding-author flags, and referenced_works
always come from OpenAlex records.
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import requests
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib_venn import venn3, venn3_circles

ROOT = Path(__file__).resolve().parent.parent  # repository root (auto-detected; no absolute paths)
RAW = ROOT / "data" / "raw"
HYDR = RAW / "hydrated"
OUT = ROOT / "results"
CHART = ROOT / "figures" / "overlap_summary.png"
RAW.mkdir(parents=True, exist_ok=True)
HYDR.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

OPENALEX = "https://api.openalex.org/works"
MAILTO = "polymer-overlap-bibliometrics@users.noreply.openalex.org"
UA = f"polymer-overlap-bibliometrics/1.1 (mailto:{MAILTO})"
SELECT = (
    "id,doi,display_name,publication_year,cited_by_count,authorships,"
    "referenced_works,abstract_inverted_index,primary_location,type,language"
)
YEAR_FROM, YEAR_TO = 2020, 2026
TARGET_N = 400

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA, "Accept": "application/json"})

# ---------------------------------------------------------------------------
# Exact query / collection definitions (documented for the report)
# ---------------------------------------------------------------------------
# Shared keyless OpenAlex *search* budget was repeatedly exhausted, so the
# collections were built from these concrete, cached pulls:
#
# Field 1 — Traditional polymer aging & degradation
#   A. Cheap list pull of the flagship journal *Polymer Degradation and
#      Stability* (ISSN 0141-3910), 2020–2026, type=article|review (2,831 works).
#   B. OpenAlex title.search phrase unions (≤4 OR operators), sorted by
#      cited_by_count, type=article|review, 2020–2026:
#        aging_or1 (complete, n=1,730):
#          "thermo-oxidative" OR "thermal-oxidative" OR "thermooxidative"
#          OR "polymer aging" OR "polymer ageing"
#        aging_or2 (first 1,000 of 2,136, budget cap):
#          "accelerated weathering" OR "photo-oxidative" OR "photo-oxidation"
#          OR "oxidative degradation" OR "UV aging"
#   Then a *title* post-filter requiring a polymer-material term AND an
#   aging term with word boundaries (so "packaging"/"imaging"/"Managing"
#   cannot match "aging"), minus environmental-toxicity / neighbour-field
#   papers. Top 400 by OpenAlex cited_by_count.
#
# Field 2 — Chemical plastic recycling (internal key: "catalytic")
#   Seeds = title-phrase matches already present in the OpenAlex collections
#   above (incl. PDS, plus high-citation pages accidentally retrieved by an
#   earlier over-broad boolean). Expanded by a one-step backward-citation
#   snowball: hydrate every work cited by ≥2 seeds (OpenAlex list-by-id,
#   cost $0.0001/50 IDs). Keep 2020–2026 articles/reviews whose *title*
#   contains a chemical-recycling / catalytic-depolymerization / upcycling
#   / hydrogenolysis / glycolysis / etc. phrase AND a polymer/plastic term.
#   Exclusive assignment then trims to ≤400 by citations.
#
# Field 3 — Polymer battery aging
#   OpenAlex title_and_abstract.search sample (800 works) of polymer
#   electrolyte / binder / separator literature, plus Europe PMC title
#   phrase harvest (DOIs hydrated via OpenAlex list-by-id when missing).
#   Keep papers whose TITLE contains a polymer-component phrase AND a
#   battery-context phrase (fuel-cell / electrolyzer excluded). This is
#   the community that studies polymer components in batteries (stability,
#   interfaces, cycling life and degradation). Top 400 by citations.
#
FIELD_ORDER = ["aging", "catalytic", "battery"]
QUERIES = {
    "aging": {
        "label_zh": "传统高分子老化与降解",
        "label_en": "Polymer aging",
        "short_zh": "传统老化",
    },
    "catalytic": {
        "label_zh": "高分子化学回收/化学降解",
        "label_en": "Chemical recycling",
        "short_zh": "化学回收",
    },
    "battery": {
        "label_zh": "聚合物电池老化",
        "label_en": "Battery aging",
        "short_zh": "电池老化",
    },
}

# ---------------------------------------------------------------------------
# Filters (title-based, word-bounded)
# ---------------------------------------------------------------------------
RE_POLY = re.compile(
    r"(polymer|polymers|polymeric|polyethylene|polypropylene|polyurethane|"
    r"elastomer|elastomers|\brubber\b|polyolefin|polyolefins|\bpvc\b|\bepoxy\b|"
    r"polyamide|\bnylon\b|polycarbonate|\bldpe\b|\bhdpe\b|\blldpe\b|\bxlpe\b|"
    r"\bepdm\b|polystyrene|\bplastic\b|\bplastics\b|poly\(ethylene|"
    r"poly\(propylene|poly\(vinyl|polyethylene terephthalate|\bpla\b|\bpmma\b|"
    r"uhmwpe|natural rubber|silicone rubber|polyester|polyimide|polyvinyl|"
    r"vinyl chloride|ethylene-propylene|nitrile rubber|\bABS\b|thermoplastic|"
    r"thermoset|polysiloxane|\bpdms\b)",
    re.I,
)
# Word boundaries on aging/ageing are essential ("packaging", "imaging",
# "Managing" otherwise match).
RE_AGING = re.compile(
    r"(\baging\b|\bageing\b|weathering|weathered|photo-?oxidat|"
    r"thermal-oxidative|thermo-oxidative|thermooxidative|"
    r"\bthermal ag(?:e|eing)\b|\buv ag(?:e|eing)\b|"
    r"oxidative degradation|oxidative ag(?:e|eing)|hygrothermal|"
    r"service[ -]life|lifetime prediction|photo[ -]?aged|\buv[ -]?aged\b|"
    r"carbonyl index|thermo-oxidat|photo[- ]?degrad|\buv degrad|\bozone ag)",
    re.I,
)
RE_ENV_TOX = re.compile(
    r"(ecotoxic|toxicity of|toxic effects?|\balgae\b|chlamydomonas|daphnia|"
    r"zebrafish|heavy metals?|\bantibiotic|breastmilk|bioaccumul|earthworm|"
    r"phytoplankton|ingestion by|sorption of|adsorption of)",
    re.I,
)
RE_CAT = re.compile(
    r"(chemical recycl|catalytic recycl|catalytic depolymer|catalytic pyrolys|"
    r"catalytic hydrogenol|hydrogenolysis|\bupcycl|depolymeri[sz]ation|"
    r"chemical upcycl|closed-loop recycl|solvolysis|glycolysis|methanolysis|"
    r"enzymatic depolymer|PET hydrolase|chemolys|alcoholysis|"
    r"catalytic (?:upcycl|deconstruct|conversion)|"
    r"pyrolysis of (?:plastic|poly|waste poly|waste plastic)|"
    r"plastic(?:s)? pyrolys)",
    re.I,
)
RE_WEAK_UPCYCLE = re.compile(r"upcyclability", re.I)
RE_BEYOND_CR = re.compile(r"beyond chemical recycl", re.I)
RE_CELLULOSE_ONLY = re.compile(r"\b(cotton cellulose|cellulose depolymer|lignocellulos)\b", re.I)
RE_BAT_COMP = re.compile(
    r"(polymer electrolytes?|solid polymer electrolytes?|gel polymer electrolytes?|"
    r"polymer binders?|polymeric binders?|polymer separators?|polymeric separators?|"
    r"PEO-based|poly\(ethylene oxide\)|composite polymer electrolytes?|"
    r"PVDF binders?|solid-state polymer electrolytes?)",
    re.I,
)
RE_BAT_CTX = re.compile(
    r"(batter(?:y|ies)|lithium[ -]?ion|li[ -]?ion|sodium[ -]?ion|na[ -]?ion|"
    r"lithium metal|li metal|solid-state batter|zinc[ -]ion batter|zn-ion)",
    re.I,
)
RE_FUELCELL = re.compile(
    r"(fuel cell|pem electroly|water electroly|chlor-alkali|membrane electrolysis)",
    re.I,
)


_DUP_MAP: dict | None = None


def _dup_map() -> dict:
    """Dropped duplicate Work ID -> kept Work ID (stage-1 deduplication, incl. the Angewandte DE/International merge)."""
    global _DUP_MAP
    if _DUP_MAP is None:
        p = ROOT / "results" / "stage1" / "duplicates_removed.csv"
        _DUP_MAP = {}
        if not p.exists():
            raise FileNotFoundError(f"Missing deduplication map {p}")
        if True:
            for r in csv.DictReader(p.open(encoding="utf-8")):
                _DUP_MAP[r["dropped"].rstrip("/").split("/")[-1]] = r["kept"].rstrip("/").split("/")[-1]
    return _DUP_MAP


def canon_ref(oid: str | None) -> str | None:
    """norm_id, then remap a reference to a removed duplicate onto the kept record."""
    i = norm_id(oid)
    return _dup_map().get(i, i) if i else None


def norm_id(oid: str | None) -> str | None:
    if not oid:
        return None
    oid = str(oid).strip()
    if "/" in oid:
        oid = oid.rstrip("/").split("/")[-1]
    return oid or None


def work_id(w: dict) -> str | None:
    return norm_id(w.get("id"))


def journal_name(w: dict) -> str:
    src = ((w.get("primary_location") or {}).get("source") or {})
    return src.get("display_name") or ""


def year_ok(w: dict) -> bool:
    y = w.get("publication_year") or 0
    typ = w.get("type") or "article"
    return YEAR_FROM <= y <= YEAR_TO and typ in ("article", "review")


def title_of(w: dict) -> str:
    return w.get("display_name") or w.get("title") or ""


def is_aging(w: dict) -> bool:
    t = title_of(w)
    if not year_ok(w):
        return False
    if not (RE_POLY.search(t) and RE_AGING.search(t)):
        return False
    if RE_ENV_TOX.search(t):
        return False
    if RE_BAT_COMP.search(t):
        return False
    if RE_CAT.search(t):
        return False
    return True


def is_catalytic(w: dict) -> bool:
    t = title_of(w)
    if not year_ok(w):
        return False
    if not (RE_CAT.search(t) and RE_POLY.search(t)):
        return False
    if RE_BEYOND_CR.search(t) or RE_WEAK_UPCYCLE.search(t):
        return False
    if RE_CELLULOSE_ONLY.search(t) and not re.search(
        r"plastic|polyethylene|polypropylene|polystyrene|polyolefin|\bPET\b", t, re.I
    ):
        return False
    if RE_BAT_COMP.search(t) and RE_BAT_CTX.search(t):
        return False
    return True


def is_battery(w: dict) -> bool:
    t = title_of(w)
    if not year_ok(w):
        return False
    if RE_FUELCELL.search(t):
        return False
    if RE_BAT_COMP.search(t) and RE_BAT_CTX.search(t):
        return True
    return False


def load_all_works() -> dict[str, dict]:
    works: dict[str, dict] = {}

    def add(w: dict):
        wid = work_id(w)
        if wid and w.get("display_name"):
            works[wid] = w

    folders = [RAW, ROOT / "data" / "raw_v1_bad", HYDR]
    for folder in folders:
        if not folder.exists():
            continue
        for p in folder.glob("*.json"):
            if p.name.startswith("epmc") or p.name.startswith("batch_"):
                continue
            try:
                data = json.loads(p.read_text())
            except Exception:
                continue
            if isinstance(data, dict) and "results" in data:
                for w in data["results"] or []:
                    add(w)
            elif isinstance(data, dict) and data.get("id"):
                add(data)
    return works


def hydrate_dois(dois: list[str], works: dict[str, dict]) -> int:
    """Hydrate missing DOIs via cheap OpenAlex list-by-id/doi ($0.0001 / batch)."""
    have = set()
    for w in works.values():
        doi = (w.get("doi") or "").lower().replace("https://doi.org/", "").strip()
        if doi:
            have.add(doi)
    missing = [d.lower().replace("https://doi.org/", "").strip() for d in dois]
    missing = [d for d in missing if d and d not in have]
    if not missing:
        print("No missing DOIs to hydrate.", flush=True)
        return 0
    print(f"Hydrating {len(missing)} missing DOIs…", flush=True)
    added = 0
    for i in range(0, len(missing), 50):
        chunk = missing[i : i + 50]
        r = SESSION.get(
            OPENALEX,
            params={
                "filter": "doi:" + "|".join(chunk),
                "per-page": min(200, len(chunk)),
                "select": SELECT,
                "mailto": MAILTO,
            },
            timeout=60,
        )
        print(
            f"  doi-batch {i} status={r.status_code} "
            f"remain_usd={r.headers.get('x-ratelimit-remaining-usd')}",
            flush=True,
        )
        if r.status_code != 200:
            print("  stop hydrate:", r.text[:250], flush=True)
            break
        data = r.json()
        (HYDR / f"doi_batch_{i}.json").write_text(json.dumps(data, ensure_ascii=False))
        for w in data.get("results") or []:
            wid = work_id(w)
            if wid:
                works[wid] = w
                (HYDR / f"{wid}.json").write_text(json.dumps(w, ensure_ascii=False))
                added += 1
        time.sleep(0.12)
    print(f"  added {added} OpenAlex records", flush=True)
    return added


def unique_authors(works: list[dict]) -> set[str]:
    out = set()
    for w in works:
        for au in w.get("authorships") or []:
            aid = norm_id((au.get("author") or {}).get("id"))
            if aid:
                out.add(aid)
    return out


def last_authors(works: list[dict]) -> set[str]:
    out = set()
    for w in works:
        for au in w.get("authorships") or []:
            if au.get("author_position") == "last":
                aid = norm_id((au.get("author") or {}).get("id"))
                if aid:
                    out.add(aid)
    return out


def corresponding_authors(works: list[dict]) -> set[str]:
    out = set()
    for w in works:
        for au in w.get("authorships") or []:
            if au.get("is_corresponding"):
                aid = norm_id((au.get("author") or {}).get("id"))
                if aid:
                    out.add(aid)
    return out


def pi_authors(works: list[dict]) -> set[str]:
    """Corresponding author(s) if flagged on the paper, else last author(s)."""
    out = set()
    for w in works:
        corr, last = [], []
        for au in w.get("authorships") or []:
            aid = norm_id((au.get("author") or {}).get("id"))
            if not aid:
                continue
            if au.get("is_corresponding"):
                corr.append(aid)
            if au.get("author_position") == "last":
                last.append(aid)
        out.update(corr if corr else last)
    return out


def overlap_stats(a: set, b: set) -> dict:
    inter, union = a & b, a | b
    smaller = min(len(a), len(b))
    return {
        "n_a": len(a),
        "n_b": len(b),
        "intersection": len(inter),
        "union": len(union),
        "pct_of_smaller": (100.0 * len(inter) / smaller) if smaller else 0.0,
        "jaccard": (len(inter) / len(union)) if union else 0.0,
    }


def exclusive_assign(candidates: dict[str, list[dict]]):
    raw_ids = {f: {work_id(w) for w in lst if work_id(w)} for f, lst in candidates.items()}
    raw_pair = {}
    for i, a in enumerate(FIELD_ORDER):
        for b in FIELD_ORDER[i + 1 :]:
            raw_pair[f"{a}|{b}"] = len(raw_ids[a] & raw_ids[b])
    raw_3 = len(raw_ids["aging"] & raw_ids["catalytic"] & raw_ids["battery"])

    # Prefer the more specific neighbour field when a paper matched two filters
    # (should be rare after the title rules above).
    priority = {"catalytic": 3, "battery": 2, "aging": 1}
    assigned_id = {}
    by_id = {}
    for f, lst in candidates.items():
        for w in lst:
            wid = work_id(w)
            if not wid:
                continue
            by_id[wid] = w
            if wid not in assigned_id or priority[f] > priority[assigned_id[wid]]:
                assigned_id[wid] = f

    assigned = {f: [] for f in FIELD_ORDER}
    for wid, f in assigned_id.items():
        assigned[f].append(by_id[wid])

    trimmed = {}
    for f in FIELD_ORDER:
        lst = sorted(
            assigned[f],
            key=lambda w: (-(w.get("cited_by_count") or 0), work_id(w) or ""),
        )
        # de-dup
        seen, uniq = set(), []
        for w in lst:
            wid = work_id(w)
            if wid in seen:
                continue
            seen.add(wid)
            uniq.append(w)
        trimmed[f] = uniq[:TARGET_N]
    debug = {
        "raw_counts": {f: len(raw_ids[f]) for f in FIELD_ORDER},
        "raw_pairwise_paper_overlap": raw_pair,
        "raw_3way_paper_overlap": raw_3,
        "assigned_before_trim": {f: len(assigned[f]) for f in FIELD_ORDER},
        "trimmed": {f: len(trimmed[f]) for f in FIELD_ORDER},
    }
    return trimmed, debug


def compute(trimmed: dict[str, list[dict]]) -> dict:
    ids = {f: {work_id(w) for w in trimmed[f]} for f in FIELD_ORDER}
    authors = {
        "all": {f: unique_authors(trimmed[f]) for f in FIELD_ORDER},
        "last": {f: last_authors(trimmed[f]) for f in FIELD_ORDER},
        "corresponding": {f: corresponding_authors(trimmed[f]) for f in FIELD_ORDER},
        "pi": {f: pi_authors(trimmed[f]) for f in FIELD_ORDER},
    }

    def pairwise(kind: str) -> dict:
        out = {}
        for a in FIELD_ORDER:
            for b in FIELD_ORDER:
                if a == b:
                    continue
                out[f"{a}|{b}"] = overlap_stats(authors[kind][a], authors[kind][b])
        return out

    three = {k: len(authors[k]["aging"] & authors[k]["catalytic"] & authors[k]["battery"]) for k in authors}

    paper_overlap = {}
    for i, a in enumerate(FIELD_ORDER):
        for b in FIELD_ORDER[i + 1 :]:
            paper_overlap[f"{a}|{b}"] = len(ids[a] & ids[b])
    paper_3 = len(ids["aging"] & ids["catalytic"] & ids["battery"])

    refs_by_field = {
        f: [
            {canon_ref(r) for r in (w.get("referenced_works") or []) if canon_ref(r)}
            for w in trimmed[f]
        ]
        for f in FIELD_ORDER
    }
    cross = {a: {} for a in FIELD_ORDER}
    for a in FIELD_ORDER:
        total_refs = sum(len(r) for r in refs_by_field[a])
        n_papers = len(trimmed[a])
        n_with_refs = sum(1 for r in refs_by_field[a] if r)
        for b in FIELD_ORDER:
            target = ids[b]
            hit_papers = hit_refs = 0
            for w, refs in zip(trimmed[a], refs_by_field[a]):
                wid = work_id(w)
                refs_eff = refs - ({wid} if wid else set())
                inter = refs_eff & target
                if inter:
                    hit_papers += 1
                    hit_refs += len(inter)
            cross[a][b] = {
                "papers_citing_at_least_one": hit_papers,
                "n_papers": n_papers,
                "n_papers_with_any_refs": n_with_refs,
                "paper_frac": (hit_papers / n_papers) if n_papers else 0.0,
                "paper_frac_among_with_refs": (hit_papers / n_with_refs) if n_with_refs else 0.0,
                "matching_reference_count": hit_refs,
                "total_references": total_refs,
                "ref_frac": (hit_refs / total_refs) if total_refs else 0.0,
            }

    counts = {}
    for f in FIELD_ORDER:
        cites = [w.get("cited_by_count") or 0 for w in trimmed[f]]
        counts[f] = {
            "n_papers": len(trimmed[f]),
            "n_authors": len(authors["all"][f]),
            "n_last": len(authors["last"][f]),
            "n_corresponding": len(authors["corresponding"][f]),
            "n_pi": len(authors["pi"][f]),
            "year_min": min((w.get("publication_year") or 9999) for w in trimmed[f]) if trimmed[f] else None,
            "year_max": max((w.get("publication_year") or 0) for w in trimmed[f]) if trimmed[f] else None,
            "median_citations": float(np.median(cites)) if cites else 0.0,
            "top_journals": [
                {"journal": k, "n": v}
                for k, v in Counter(journal_name(w) or "(unknown)" for w in trimmed[f]).most_common(8)
            ],
        }
    authors_ser = {kind: {f: sorted(s) for f, s in d.items()} for kind, d in authors.items()}
    return {
        "counts": counts,
        "authors": authors_ser,
        "pairwise_all": pairwise("all"),
        "pairwise_last": pairwise("last"),
        "pairwise_corresponding": pairwise("corresponding"),
        "pairwise_pi": pairwise("pi"),
        "three_way": three,
        "paper_overlap": paper_overlap,
        "paper_overlap_3way": paper_3,
        "cross_citation": cross,
    }




def plot_summary(summary: dict, out_path: Path, english: bool = False) -> None:
    """Journal-style figure: compact Venns + directed citation heatmap.

    No titles, footnotes, or numeric KPI callout columns. Overlaps are shown
    as Venn diagrams; citation rates as a directed heatmap (row → column).
    """
    from journal_style import setup_style, panel_label, community_labels
    from matplotlib.colors import LinearSegmentedColormap
    import csv

    setup_style()
    if english:
        labels = list(community_labels(True))
        t_pi, t_all, t_pap, t_cite = (
            "PI authors",
            "All authors",
            "Papers",
            "Citations (row→col.)",
        )
        xlab, ylab = "Cited (column)", "Citing"
        cbar_cite = "row→col. %"
    else:
        labels = list(community_labels(False))
        t_pi, t_all, t_pap, t_cite = (
            "通讯/末位作者",
            "全部作者",
            "论文样本",
            "互引率（行 → 列）",
        )
        xlab, ylab = "被引（列）", "施引（行）"
        cbar_cite = "行→列 %"

    colors = ["#0072B2", "#D55E00", "#009E73"]

    # Paper ID sets from the saved sample tables (always available).
    paper_sets = []
    for f in FIELD_ORDER:
        ids = set()
        with (OUT / f"works_{f}.csv").open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                ids.add(row["openalex_id"])
        paper_sets.append(ids)

    def _region_counts(sets):
        A, B, C = (set(s) for s in sets)
        return {
            "100": len(A - B - C),
            "010": len(B - A - C),
            "001": len(C - A - B),
            "110": len((A & B) - C),
            "101": len((A & C) - B),
            "011": len((B & C) - A),
            "111": len(A & B & C),
        }

    def draw_schematic_triple_venn(ax, counts, title, letter):
        """Equal-radius 3-circle Venn with a clearly visible 3-way region.

        Used when a non-zero triple intersection would collapse to a point
        under an area-proportional layout (the all-author 3-way count is 1
        versus exclusive counts of about 1,600-1,900). Region areas are
        therefore not proportional to counts. Circle radii are equal because
        the three all-author set sizes are nearly equal.
        """
        from matplotlib.patches import Circle

        R = 1.0
        # Centre-to-centre distance that leaves a distinct central petal
        # large enough for the count "1" and pairwise lenses large enough
        # for 28 / 14 / 8, without suggesting that the overlaps are large.
        d = 1.28 * R
        ca = np.array([-d / 2.0, d / (2.0 * np.sqrt(3.0))])
        cb = np.array([d / 2.0, d / (2.0 * np.sqrt(3.0))])
        cc = np.array([0.0, -d / np.sqrt(3.0)])
        for center, color in zip((ca, cb, cc), colors):
            ax.add_patch(
                Circle(
                    center,
                    R,
                    facecolor=color,
                    edgecolor="#333333",
                    linewidth=0.6,
                    alpha=0.55,
                    zorder=1,
                )
            )

        def away_from_centroid(center, scale):
            return center + center / np.linalg.norm(center) * scale

        h = float(np.sqrt(max(R**2 - (d / 2.0) ** 2, 0.0)))
        ab, ac, bc = (ca + cb) / 2.0, (ca + cc) / 2.0, (cb + cc) / 2.0
        pos = {
            "100": away_from_centroid(ca, 0.38 * R),
            "010": away_from_centroid(cb, 0.38 * R),
            "001": away_from_centroid(cc, 0.38 * R),
            "110": ab + (ab - cc) / np.linalg.norm(ab - cc) * 0.45 * h,
            "101": ac + (ac - cb) / np.linalg.norm(ac - cb) * 0.45 * h,
            "011": bc + (bc - ca) / np.linalg.norm(bc - ca) * 0.45 * h,
            "111": np.array([0.0, 0.0]),
        }
        for sid, xy in pos.items():
            is_triple = sid == "111"
            exclusive = sid in ("100", "010", "001")
            ax.text(
                xy[0],
                xy[1],
                str(counts[sid]),
                ha="center",
                va="center",
                fontsize=8.0 if is_triple else (7.2 if exclusive else 7.0),
                fontweight="bold" if is_triple else "normal",
                color="#1a1a1a",
                zorder=5,
            )
        ax.text(ca[0] - 0.15, ca[1] + R + 0.12, labels[0], ha="center", va="bottom", fontsize=7.2, linespacing=0.95)
        ax.text(cb[0] + 0.15, cb[1] + R + 0.12, labels[1], ha="center", va="bottom", fontsize=7.2, linespacing=0.95)
        ax.text(cc[0], cc[1] - R - 0.12, labels[2], ha="center", va="top", fontsize=7.2, linespacing=0.95)
        ax.set_aspect("equal")
        xs = np.array([ca[0] - R, cb[0] + R])
        ys = np.array([cc[1] - R, ca[1] + R])
        xspan = xs[1] - xs[0]
        yspan = ys[1] - ys[0]
        ax.set_xlim(xs[0] - 0.16 * xspan, xs[1] + 0.16 * xspan)
        ax.set_ylim(ys[0] - 0.22 * yspan, ys[1] + 0.32 * yspan)
        ax.set_axis_off()
        ax.set_anchor("N")
        panel_label(ax, letter, title, x=0.02, y=1.06)

    def draw_venn(ax, sets, title, letter):
        counts = _region_counts(sets)
        # A non-zero 3-way count of 1 is invisible in an area-proportional
        # layout against exclusive counts of ~1,700. Draw a true 3-circle
        # intersection and place the count inside it.
        if counts["111"] > 0:
            draw_schematic_triple_venn(ax, counts, title, letter)
            return

        v = venn3(
            subsets=sets,
            set_labels=labels,
            set_colors=colors,
            alpha=0.55,
            ax=ax,
        )
        venn3_circles(subsets=sets, linestyle="solid", linewidth=0.6, color="#333333", ax=ax)
        for text in v.set_labels or []:
            if text is not None:
                text.set_fontsize(7.2)
                text.set_fontweight("normal")
                text.set_linespacing(0.95)
        # Keep main circle counts inside; pull narrow overlap counts out with bent leader lines.
        callout_ids = ("110", "101", "011", "111")
        for sid in ("100", "010", "001"):
            lbl = v.get_label_by_id(sid)
            if lbl is not None:
                lbl.set_fontsize(7.2)

        # Compute bounding box of circles to place leader-line callouts cleanly outside.
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        xspan = xlim[1] - xlim[0]
        yspan = ylim[1] - ylim[0]

        callout_offsets = {
            # (dx_frac, dy_frac, ha, connectionstyle)
            "110": (0.0, 0.28, "center", "arc3,rad=0.0"),
            "101": (-0.28, -0.14, "right", "angle,angleA=0,angleB=60,rad=2"),
            "011": (0.28, -0.14, "left", "angle,angleA=0,angleB=-60,rad=2"),
            "111": (0.26, 0.22, "left", "angle,angleA=0,angleB=55,rad=2"),
        }
        # If 111 is present, shift 110 slightly left so 110 and 111 never collide.
        # (Retained for safety; the 111 > 0 case now uses the schematic layout.)
        lbl_111 = v.get_label_by_id("111")
        has_111 = lbl_111 is not None and lbl_111.get_text().strip() not in ("", "0")
        if has_111:
            callout_offsets["110"] = (-0.14, 0.28, "right", "angle,angleA=0,angleB=-75,rad=2")
            callout_offsets["111"] = (0.14, 0.42, "left", "angle,angleA=0,angleB=75,rad=2")

        for sid in callout_ids:
            lbl = v.get_label_by_id(sid)
            if lbl is None:
                continue
            val_txt = lbl.get_text().strip()
            lbl.set_text("")
            if val_txt in ("", "0"):
                continue
            pos = lbl.get_position()
            dx, dy, ha, conn = callout_offsets[sid]
            tx = pos[0] + dx * xspan
            ty = pos[1] + dy * yspan
            ax.annotate(
                val_txt,
                xy=(pos[0], pos[1]),
                xytext=(tx, ty),
                ha=ha,
                va="center",
                fontsize=7.0,
                color="#1a1a1a",
                arrowprops=dict(
                    arrowstyle="-",
                    color="#444444",
                    lw=0.65,
                    shrinkA=2,
                    shrinkB=0,
                    connectionstyle=conn,
                ),
            )
            ax.plot(pos[0], pos[1], marker="o", markersize=1.8, color="#333333", zorder=5)
        ax.set_xlim(xlim[0] - 0.12 * xspan, xlim[1] + 0.12 * xspan)
        ax.set_ylim(ylim[0] - 0.08 * yspan, ylim[1] + 0.16 * yspan)
        ax.set_axis_off()
        ax.set_anchor("N")
        panel_label(ax, letter, title, x=0.02, y=1.06)

    fig = plt.figure(figsize=(7.2, 6.15), dpi=600)
    fig.patch.set_facecolor("white")

    ax_a = fig.add_axes([0.02, 0.54, 0.44, 0.40])
    ax_b = fig.add_axes([0.52, 0.54, 0.44, 0.40])
    ax_c = fig.add_axes([0.02, 0.06, 0.44, 0.40])
    ax_d = fig.add_axes([0.58, 0.12, 0.28, 0.32])
    cax = fig.add_axes([0.875, 0.12, 0.014, 0.32])

    pi_sets = [set(summary["authors"]["pi"][k]) for k in FIELD_ORDER]
    all_sets = [set(summary["authors"]["all"][k]) for k in FIELD_ORDER]
    draw_venn(ax_a, pi_sets, t_pi, "a")
    draw_venn(ax_b, all_sets, t_all, "b")
    draw_venn(ax_c, paper_sets, t_pap, "c")

    cite_mat = np.zeros((3, 3))
    for i, a in enumerate(FIELD_ORDER):
        for j, b in enumerate(FIELD_ORDER):
            cite_mat[i, j] = 100.0 * summary["cross_citation"][a][b]["paper_frac"]

    cmap = LinearSegmentedColormap.from_list(
        "ct", ["#FFF5EB", "#FDD0A2", "#FD8D3C", "#D94801", "#7F2704"]
    )
    vmax = max(25.0, float(np.nanmax(cite_mat)) * 1.05)
    im = ax_d.imshow(cite_mat, cmap=cmap, vmin=0, vmax=vmax)
    ax_d.set_xticks(range(3), labels, fontsize=6.2)
    ax_d.set_yticks(range(3), labels, fontsize=6.2)
    for lab in list(ax_d.get_xticklabels()) + list(ax_d.get_yticklabels()):
        lab.set_linespacing(0.95)
    for i in range(3):
        for j in range(3):
            val = cite_mat[i, j]
            color = "white" if val >= vmax * 0.62 else "#1a1a1a"
            ax_d.text(j, i, f"{val:.1f}", ha="center", va="center", fontsize=7, color=color)
    ax_d.tick_params(length=0)
    ax_d.set_xlabel(xlab, fontsize=7, labelpad=4)
    ax_d.set_ylabel(ylab, fontsize=7, labelpad=6)
    for spine in ax_d.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.5)
        spine.set_color("#CCCCCC")
    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label(cbar_cite, fontsize=7)
    cbar.ax.tick_params(labelsize=6.5, width=0.5, length=2)
    cbar.outline.set_linewidth(0.5)
    panel_label(ax_d, "d", t_cite, x=-0.12, y=1.15)

    fig.savefig(out_path, dpi=600, facecolor="white")
    fig.savefig(out_path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out_path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print(f"Wrote chart: {out_path}", flush=True)


def write_outputs(trimmed: dict[str, list[dict]], summary: dict, assign_debug: dict, n_loaded: int) -> None:
    for f in FIELD_ORDER:
        path = OUT / f"works_{f}.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(
                fh,
                fieldnames=["openalex_id", "doi", "year", "cited_by_count", "journal", "title", "n_authors", "n_refs"],
            )
            wr.writeheader()
            for w in trimmed[f]:
                wr.writerow(
                    {
                        "openalex_id": work_id(w),
                        "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                        "year": w.get("publication_year"),
                        "cited_by_count": w.get("cited_by_count"),
                        "journal": journal_name(w),
                        "title": w.get("display_name"),
                        "n_authors": len(w.get("authorships") or []),
                        "n_refs": len(w.get("referenced_works") or []),
                    }
                )
        top10 = trimmed[f][:10]
        rng = random.Random(42)
        rest = trimmed[f][10:]
        random15 = rng.sample(rest, min(15, len(rest))) if rest else []
        lines = [
            f"# {QUERIES[f]['label_zh']} / {QUERIES[f]['label_en']}",
            f"# n={len(trimmed[f])}",
            "",
            "## Top 10 by OpenAlex cited_by_count",
        ]
        for w in top10:
            lines.append(f"[{w.get('cited_by_count', 0):4d} | {w.get('publication_year')}] {w.get('display_name')}")
        lines += ["", "## Random 15 from the remaining sample (seed=42)"]
        for w in random15:
            lines.append(f"[{w.get('cited_by_count', 0):4d} | {w.get('publication_year')}] {w.get('display_name')}")
        (OUT / f"sample_titles_{f}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def write_pair_csv(path: Path, pairwise: dict, three: int, kind: str):
        with path.open("w", newline="", encoding="utf-8") as fh:
            wr = csv.writer(fh)
            wr.writerow(["kind", "field_a", "field_b", "n_a", "n_b", "intersection", "union", "pct_of_smaller", "jaccard"])
            for i, a in enumerate(FIELD_ORDER):
                for b in FIELD_ORDER[i + 1 :]:
                    st = pairwise[f"{a}|{b}"]
                    wr.writerow([kind, a, b, st["n_a"], st["n_b"], st["intersection"], st["union"],
                                 f"{st['pct_of_smaller']:.4f}", f"{st['jaccard']:.6f}"])
            wr.writerow([kind, "aging+catalytic+battery", "", "", "", three, "", "", ""])

    write_pair_csv(OUT / "author_overlap_all.csv", summary["pairwise_all"], summary["three_way"]["all"], "all_authors")
    write_pair_csv(OUT / "author_overlap_last.csv", summary["pairwise_last"], summary["three_way"]["last"], "last_authors")
    write_pair_csv(OUT / "author_overlap_corresponding.csv", summary["pairwise_corresponding"], summary["three_way"]["corresponding"], "corresponding")
    write_pair_csv(OUT / "author_overlap_pi.csv", summary["pairwise_pi"], summary["three_way"]["pi"], "pi_corr_or_last")

    with (OUT / "cross_citation.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["citing_field", "cited_field", "papers_citing_at_least_one", "n_papers",
                     "paper_frac", "paper_frac_among_with_refs", "matching_reference_count",
                     "total_references", "ref_frac"])
        for a in FIELD_ORDER:
            for b in FIELD_ORDER:
                c = summary["cross_citation"][a][b]
                wr.writerow([a, b, c["papers_citing_at_least_one"], c["n_papers"],
                             f"{c['paper_frac']:.6f}", f"{c['paper_frac_among_with_refs']:.6f}",
                             c["matching_reference_count"], c["total_references"], f"{c['ref_frac']:.6f}"])

    json_summary = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "source": "OpenAlex Works API https://api.openalex.org/works",
        "years": [YEAR_FROM, YEAR_TO],
        "target_n_per_field": TARGET_N,
        "n_openalex_records_loaded": n_loaded,
        "query_definitions": {
            "aging": {
                **QUERIES["aging"],
                "method": (
                    "Union of (i) all 2020–2026 article/review records in Polymer Degradation "
                    "and Stability (ISSN 0141-3910) via OpenAlex list filter; (ii) OpenAlex "
                    "title.search phrase unions aging_or1 (complete) and aging_or2 (first 1000 "
                    "of 2136, budget-capped). Post-filter: title must contain a polymer-material "
                    "term AND an aging term with word boundaries; exclude environmental-toxicity, "
                    "catalytic-recycling and battery-component titles. Rank by cited_by_count, top 400."
                ),
                "openalex_title_phrase_unions": {
                    "aging_or1": '"thermo-oxidative" OR "thermal-oxidative" OR "thermooxidative" OR "polymer aging" OR "polymer ageing"',
                    "aging_or2": '"accelerated weathering" OR "photo-oxidative" OR "photo-oxidation" OR "oxidative degradation" OR "UV aging"',
                },
                "sanity_check_journal": "Polymer Degradation and Stability (ISSN 0141-3910)",
            },
            "catalytic": {
                **QUERIES["catalytic"],
                "method": (
                    "Title-phrase seeds found inside the cached OpenAlex collections (including PDS "
                    "and high-citation pages), expanded by a one-step backward citation snowball "
                    "(hydrate works cited by ≥2 seeds via OpenAlex list-by-id). Keep 2020–2026 "
                    "articles/reviews whose title contains a chemical-recycling / catalytic-"
                    "depolymerization / upcycling / hydrogenolysis / glycolysis phrase AND a "
                    "polymer/plastic term. Rank by cited_by_count, cap at 400."
                ),
            },
            "battery": {
                **QUERIES["battery"],
                "method": (
                    "OpenAlex title_and_abstract sample of polymer electrolyte/binder/separator "
                    "literature (800 works, 2020–2026) plus Europe PMC title-phrase DOI harvest "
                    "hydrated to OpenAlex. Keep papers whose TITLE contains a polymer-component "
                    "phrase AND a battery-context phrase; exclude fuel-cell/electrolyzer papers. "
                    "Rank by cited_by_count, cap at 400."
                ),
            },
        },
        "assignment": assign_debug,
        "counts": summary["counts"],
        "paper_overlap_after_assignment": summary["paper_overlap"],
        "paper_overlap_3way_after_assignment": summary["paper_overlap_3way"],
        "pairwise_all_authors": summary["pairwise_all"],
        "pairwise_last_authors": summary["pairwise_last"],
        "pairwise_corresponding_authors": summary["pairwise_corresponding"],
        "pairwise_pi": summary["pairwise_pi"],
        "three_way": summary["three_way"],
        "cross_citation": summary["cross_citation"],
        "caveats": [
            "Precision-oriented sample, not a complete census of each field.",
            "OpenAlex keyless *search* budget on the shared IP was exhausted mid-collection; field 2 therefore uses a seed + co-citation snowball rather than a complete phrase-search pull. Snowball slightly favours papers already cited by the seeds.",
            "aging_or2 was capped at the first 1,000 of 2,136 hits for the same budget reason; flagship-journal coverage plus aging_or1 are complete.",
            "Traditional-aging titles were filtered with word-bounded 'aging/ageing' so 'packaging', 'imaging' and 'Managing' cannot match.",
            "The battery sample is the polymer-electrolyte/binder/separator battery community (titles rarely use the word 'aging' itself; stability, interface and cycling-life papers by the same groups are included).",
            "Author overlap uses OpenAlex author IDs. PI = is_corresponding if present on a paper, else last author (author_position=last).",
            "Cross-citation rates are computed only against papers in our three samples, not the entire literature. Absolute percentages are downward-biased; pairwise contrasts are the meaningful quantity. paper_frac_among_with_refs is also reported because OpenAlex reference coverage is incomplete for some journals.",
            "Manual verification (2026-11-30): the single 3-way last/all-author OpenAlex ID A5100711346 is Sichuan University's Yu-Zhong Wang (王玉忠), ORCID 0000-0001-8694-4106, on all 13 sample papers (5 aging, 6 catalytic, 2 battery). Crossref author lists of the two battery papers match. Headline 3-way counts are unchanged after verification (all-authors=1, last-authors=1, PIs=0). The OpenAlex *profile* lists 'Wei Yang' as a name alternative and extra observed ORCIDs, but that does not affect any paper in these samples. All 13 pairwise overlapping PI IDs were also name/ORCID/institution-consistent. See results/verification_3way_author.md.",
        ],
        "chart": str(out_path) if False else str(CHART),
    }
    (OUT / "summary.json").write_text(json.dumps(json_summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "author_ids.json").write_text(json.dumps(summary["authors"], ensure_ascii=False), encoding="utf-8")
    print(f"Wrote tables and summary under {OUT}", flush=True)


def print_sanity(trimmed: dict[str, list[dict]]) -> None:
    for f in FIELD_ORDER:
        print("\n" + "=" * 78)
        print(f"{QUERIES[f]['label_zh']}  n={len(trimmed[f])}")
        print("Top 8 titles:")
        for w in trimmed[f][:8]:
            print(f"  [{w.get('cited_by_count'):4d} {w.get('publication_year')}] {w.get('display_name')}")


def main() -> int:
    print("Loading cached OpenAlex works…", flush=True)
    works = load_all_works()
    print(f"  loaded {len(works)} unique OpenAlex works", flush=True)

    epmc_path = RAW / "epmc_battery.json"
    if epmc_path.exists():
        epmc = json.loads(epmc_path.read_text())
        dois = [x.get("doi") for x in epmc if x.get("doi")]
        hydrate_dois(dois, works)

    candidates = {
        "aging": [w for w in works.values() if is_aging(w)],
        "catalytic": [w for w in works.values() if is_catalytic(w)],
        "battery": [w for w in works.values() if is_battery(w)],
    }
    print("Candidate counts before exclusive assignment / trim:",
          {k: len(v) for k, v in candidates.items()}, flush=True)

    trimmed, debug = exclusive_assign(candidates)
    print("Assignment:", json.dumps(debug, indent=2), flush=True)
    print_sanity(trimmed)

    summary = compute(trimmed)
    write_outputs(trimmed, summary, debug, n_loaded=len(works))

    print("\n" + "#" * 78)
    print("COUNTS")
    for f in FIELD_ORDER:
        c = summary["counts"][f]
        print(f"  {f}: papers={c['n_papers']} authors={c['n_authors']} "
              f"last={c['n_last']} corr={c['n_corresponding']} pi={c['n_pi']}")
    print("PAPER OVERLAP", summary["paper_overlap"], "3way", summary["paper_overlap_3way"])
    print("AUTHOR OVERLAP (all / last / PI)")
    for i, a in enumerate(FIELD_ORDER):
        for b in FIELD_ORDER[i + 1 :]:
            for kind, key in [("all", "pairwise_all"), ("last", "pairwise_last"), ("PI", "pairwise_pi")]:
                st = summary[key][f"{a}|{b}"]
                print(f"  {a}∩{b} {kind}: n={st['intersection']}  "
                      f"{st['pct_of_smaller']:.2f}% of smaller  Jaccard={st['jaccard']:.4f}")
    print("3-WAY", summary["three_way"])
    print("CROSS-CITATION (paper-level frac of A citing ≥1 in B sample)")
    for a in FIELD_ORDER:
        for b in FIELD_ORDER:
            c = summary["cross_citation"][a][b]
            print(f"  {a}→{b}: {c['papers_citing_at_least_one']}/{c['n_papers']} "
                  f"= {100*c['paper_frac']:.2f}%   refs {c['matching_reference_count']}/{c['total_references']} "
                  f"= {100*c['ref_frac']:.3f}%")

    plot_summary(summary, CHART)
    return 0


if __name__ == "__main__":
    sys.exit(main())
