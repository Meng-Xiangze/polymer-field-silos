#!/usr/bin/env python3
"""v3 sensitivity analyses on the frozen 973-work snapshot (zero network calls).

All analyses re-use the frozen snapshot (``snapshot/works_*.jsonl``), the sample
title lists (``results/works_*.csv``), the cached OpenAlex source metadata and
the matched SCImago 2025 subset. No new OpenAlex records are retrieved.

Outputs (``results/``)
----------------------
* ``similarity_decomposition.csv``   – method/object similarity for five item sets
  (all 20 methods; 19 methods excluding mechanical testing; 7 polymer families;
  7 physicochemical processes/properties; all 14 objects) and the contribution of
  mechanical testing to each pairwise dot product. Prevalence is
  *abstract-reported prevalence* (share of papers with a reconstructed abstract
  whose abstract matches the item dictionary).
* ``citation_breadth_intensity.csv`` – citation breadth (share of citing papers
  with >= 1 reference to the other sample) versus citation intensity (share of
  all references, references per citing paper, references per paper).
* ``sensitivity_battery_strict.csv`` – strict battery polymer-aging subset
  (title/abstract regex ``RE_BATTERY_STRICT``) versus the full battery sample.
* ``aging_recycling_boundary_audit.csv`` – every aging paper flagged by
  ``RE_BOUNDARY_SCAN`` with the manual classification in ``BOUNDARY_MANUAL``.
* ``sensitivity_aging_boundary.csv`` – key metrics with the chemical-recycling
  boundary papers removed from the aging sample.
* ``abstract_availability_bias.csv`` – papers with vs. without an abstract.
* ``article_review_split.csv`` – document types and journal impact without reviews.
* ``case_studies.csv`` – paired chemical-mechanism case studies (Table 3).

Run from the repository root: ``python analyze_sensitivity.py`` (also called by
``reproduce_offline.py``).
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

import analyze_overlap as ao
import analyze_methods_objects as amo
import analyze_journal_impact as aji

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "snapshot"
OUT = ROOT / "results"
FL = ao.FIELD_ORDER  # ["aging", "catalytic", "battery"]

# ---------------------------------------------------------------------------
# Item sets for the similarity decomposition
# ---------------------------------------------------------------------------
POLYMER_FAMILIES = [it["id"] for it in amo.OBJECTS_C if it["category"] == "backbone"]
PHYSCHEM = [it["id"] for it in amo.OBJECTS_C if it["category"] == "physicochem"]
METHOD_IDS = [it["id"] for it in amo.METHODS_C]
ITEM_SETS = [
    ("methods_all", "All methods", "method", METHOD_IDS),
    ("methods_excl_mechanical", "Methods excluding mechanical testing", "method",
     [m for m in METHOD_IDS if m != "mechanical"]),
    ("objects_polymer_families", "Polymer material families", "object", POLYMER_FAMILIES),
    ("objects_physicochemical", "Physicochemical processes and properties", "object", PHYSCHEM),
    ("objects_all", "All research objects", "object", [it["id"] for it in amo.OBJECTS_C]),
]

# ---------------------------------------------------------------------------
# 3a. Strict battery polymer-aging subset (title OR reconstructed abstract)
# ---------------------------------------------------------------------------
RE_BATTERY_STRICT = re.compile(
    r"\b(?:degrad\w*|aging|ageing|decompos\w*|chemical(?:ly)? stab\w*|side[- ]reactions?|failures?"
    r"|capacity (?:fad\w*|decay|loss)|thermal(?:ly)? stab\w*|hydroly\w*|oxidati\w*|scission)\b",
    re.I,
)

# ---------------------------------------------------------------------------
# 3b. Aging–recycling boundary scan (title OR abstract) + manual classification
# ---------------------------------------------------------------------------
RE_BOUNDARY_SCAN = re.compile(
    r"\b(?:\w*recycl\w*|upcycl\w*|depolymeri[sz]\w*|valori[sz]\w*|recover\w*|reclam\w*|devulcani[sz]\w*"
    r"|circular\w*|chemolys\w*|solvolys\w*|pyrolys\w*)\b",
    re.I,
)
# Manual decision for every flagged aging paper (read title + full reconstructed abstract).
# B = chemical-recycling / upcycling / reclamation / valorization boundary paper (excluded in 3b);
# M = mechanical recycling or reprocessing studied as an ageing factor (retained; secondary check);
# N = keyword false positive or other focus (retained).
BOUNDARY_MANUAL = {
    "W3026095175": ("B", "Thermal-oxidative reclamation (devulcanization) of waste tyre rubber for reuse"),
    "W3123292604": ("B", "H2O2-induced thermo-oxidative reclamation of vulcanized SBR"),
    "W4223988575": ("B", "Recovery/reutilization of epoxy thermoset via controllable oxidative C–N cleavage"),
    "W4293766287": ("B", "Oxidative degradation of epoxy thermosets with full product recovery (C–C, C–O, C–N cleavage)"),
    "W4313680653": ("B", "Recycling of ammonia-cured epoxy by nitric-acid oxidative degradation"),
    "W4361217479": ("B", "Review: metalloenzyme oxidative degradation and valorization of biopolymers and plastics"),
    "W4385801293": ("B", "Organocatalytic aerobic oxidative degradation of PS to aromatic acids (upcycling)"),
    "W4388015698": ("B", "FeCl3 photocatalytic aerobic oxidation of PS to benzoic acid (upcycling)"),
    "W4392518557": ("B", "Uranyl photocatalysed oxidative degradation of PS to benzoic acid (up-recycling)"),
    "W4393981328": ("B", "Tandem oxidative degradation of PE to functional chemicals (circular recycling)"),
    "W4404800865": ("B", "Thermo-oxidative degradation of vulcanized BR under thermal recycling conditions"),
    "W3022748515": ("B", "Devulcanization of ground tyre rubber by thermo-oxidation and microwave treatment"),
    "W4206501116": ("B", "Thermo-oxidative reclamation of green tyre rubber"),
    "W4416724366": ("B", "Photo-oxidative C=C cleavage of post-consumer thermoset rubbers for recycling"),
    "W2998645585": ("M", "Multiple UVA ageing/mechanical recycling steps of stabilized polymer"),
    "W3044659557": ("M", "PP degradation during reprocessing (recyclates)"),
    "W4312083024": ("M", "Mechanical recycling and hygrothermal ageing of thermoplastic composites"),
    "W4313547146": ("M", "Thermo-oxidative degradation of PP and implications for recyclability"),
    "W4316039118": ("M", "UV ageing of recycled versus virgin PP flax composites"),
    "W4318594431": ("M", "Contamination and thermo-oxidative degradation of post-consumer recyclates"),
    "W4381112581": ("M", "Accelerated weathering of recyclable natural-fibre composites"),
    "W4391649499": ("M", "Role of mechanical recycling in UV/thermal ageing of PP copolymer"),
    "W4392697546": ("M", "Recycling and UV ageing of 3D-printed high-performance thermoplastics"),
    "W4398780439": ("M", "Recycled tyre carbon black/HDPE composite: mechanical properties and ageing"),
    "W4403108991": ("M", "Recyclability of ELV bumpers: degradation of mechanically recycled PP"),
    "W4407942793": ("M", "Mechanical recycling of HDPE packaging: contamination, ageing and reprocessing"),
    "W3005315956": ("N", "'Recoveries' of mechanical properties (keyword false positive)"),
    "W3005747370": ("N", "'Recovery' of properties after water absorption (keyword false positive)"),
    "W3042612186": ("N", "Py-GC/MS used as analytical method (keyword false positive)"),
    "W3130004099": ("N", "Catalyst residues and onset of PP degradation/pyrolysis (thermal stability)"),
    "W3181172803": ("N", "Pyrolysis used as analytical method (keyword false positive)"),
    "W4200143705": ("N", "Pyrolysis/thermo-oxidative decomposition kinetics of nylon waste (no recycling framing)"),
    "W4225759403": ("N", "ReaxFF simulation of thermo-oxidative pyrolysis of epoxy (thermal stability)"),
    "W4306745059": ("N", "Thermo-oxidative degradation of engineering plastics (keyword false positive)"),
    "W4322774552": ("N", "Asphalt modification; 'recover' refers to elastic recovery"),
    "W4376107928": ("N", "ROS-driven PS biodegradation in insect gut (biodegradation, not recycling)"),
    "W4382196311": ("N", "Stabilizer in thermo-oxidative degradation of TPU ('depolymerization' as mechanism)"),
    "W4388208949": ("N", "Photocatalytic remediation of PE microplastics (environmental treatment)"),
    "W4399357614": ("N", "Thermo-oxidation products of polyimide plastics (pyrolysis as method)"),
    "W4400655194": ("N", "TG-FTIR of PVC insulation (pyrolysis as method)"),
    "W4412068678": ("N", "Rubber-modified asphalt; 'recovery' refers to elastic recovery"),
    "W4407365342": ("N", "Thermal oxidative degradation of cured epoxies ('pyrolysis' as mechanism stage)"),
    "W7154686908": ("N", "Thermo-oxidative degradation of vitrimers (recyclability mentioned as motivation)"),
}

# ---------------------------------------------------------------------------
# 5. Paired chemical-mechanism case studies (selection documented in SI Table S11)
# ---------------------------------------------------------------------------
CASES = [
    {"case": 1, "polymer": "Polystyrene (PS)",
     "pathway": "Shared steps: radical oxidation and oxidative chain scission to oxygenated (carbonyl/carboxyl) fragments; initiation differs (UV weathering vs. acid-catalysed singlet-oxygen generation under visible light)",
     "works": ["W3161872094", "W4220739075"]},
    {"case": 2, "polymer": "Polystyrene (PS)",
     "pathway": "FeCl3/light-driven aerobic oxidation to benzoic acid; both papers frame the work as chemical upcycling (title-terminology and classification-boundary case)",
     "works": ["W4388015698", "W4220720197"]},
    {"case": 3, "polymer": "Epoxy–amine networks (DGEBA-type)",
     "pathway": "Shared steps: oxidative C–N and C–C bond cleavage at amine cross-links; full pathways differ (early thermal oxidation vs. catalytic oxidative recycling)",
     "works": ["W3012250639", "W4395076755"]},
    {"case": 4, "polymer": "Poly(ethylene terephthalate) (PET)",
     "pathway": "Shared step: ester-bond hydrolysis of PET; conditions differ (long-term hydrolytic aging vs. catalyst-free alkaline hydrolysis)",
     "works": ["W4380147706", "W3044251805"]},
    {"case": 5, "polymer": "Poly(ethylene oxide)/poly(ethylene glycol)",
     "pathway": "Related polyether oxidation chemistry: bulk H2O2 oxidation of PEG vs. interfacial oxidation products (XPS) in a study of Li-dendrite-driven cell failure",
     "works": ["W3092190428", "W4315436864"]},
]


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load_works() -> dict[str, list[dict]]:
    """Snapshot works with title (from results/works_*.csv) and reconstructed abstract."""
    out: dict[str, list[dict]] = {}
    for f in FL:
        titles = {r["openalex_id"]: r for r in csv.DictReader((OUT / f"works_{f}.csv").open(encoding="utf-8"))}
        rows = []
        for line in (SNAP / f"works_{f}.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            w = json.loads(line)
            wid = w["id"].rsplit("/", 1)[-1]
            w["wid"] = wid
            w["title_text"] = titles[wid]["title"]
            w["abstract_text"] = amo.reconstruct_abstract(w.get("abstract_inverted_index"))
            w["refs"] = {ao.canon_ref(r) for r in (w.get("referenced_works") or []) if ao.canon_ref(r)} - {wid}
            rows.append(w)
        out[f] = rows
    return out


def impact_lookup() -> dict[str, dict]:
    papers = aji.attach_metrics(aji.load_papers(), aji.load_oa_sources(fetch=False), aji.load_scimago())
    return {p["openalex_work_id"]: p for p in papers}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def prevalence(works: list[dict], compiled) -> dict[str, dict]:
    pool = [w for w in works if w["abstract_text"].strip()]
    n = len(pool)
    cnt: dict[str, int] = defaultdict(int)
    for w in pool:
        for i in set(amo.detect(w["abstract_text"], compiled)):
            cnt[i] += 1
    return {it["id"]: {"count": cnt.get(it["id"], 0), "n": n, "prevalence": cnt.get(it["id"], 0) / n if n else 0.0}
            for it in compiled}


def present(st: dict, ids: list[str]) -> set[str]:
    return {i for i in ids if st[i]["prevalence"] >= 0.05 or st[i]["count"] >= 3}


def sim(sa: dict, sb: dict, ids: list[str]) -> dict:
    a = np.array([sa[i]["prevalence"] for i in ids]); b = np.array([sb[i]["prevalence"] for i in ids])
    pa, pb = present(sa, ids), present(sb, ids)
    inter, union = pa & pb, pa | pb
    dot = float(a @ b)
    return {"cosine": amo.cosine(a, b), "weighted_jaccard": amo.weighted_jaccard(a, b),
            "n_shared_present": len(inter), "n_union_present": len(union),
            "set_jaccard": len(inter) / len(union) if union else 0.0, "dot": dot}


def all_sims(stats_m: dict, stats_o: dict, pairs: list[tuple[str, str]]) -> dict:
    out = {}
    for key, label, kind, ids in ITEM_SETS:
        st = stats_m if kind == "method" else stats_o
        for a, b in pairs:
            out[(key, f"{a}|{b}")] = sim(st[a], st[b], ids)
    return out


def cross(citing: list[dict], cited: list[dict]) -> dict:
    target = {w["wid"] for w in cited}
    n = len(citing)
    hits = [len(w["refs"] & target) for w in citing]
    tot = sum(len(w["refs"]) for w in citing)
    n_cit = sum(1 for h in hits if h)
    m = sum(hits)
    return {"n_papers": n, "papers_citing": n_cit, "paper_frac": n_cit / n if n else 0.0,
            "matching_refs": m, "total_refs": tot, "ref_frac": m / tot if tot else 0.0,
            "refs_per_citing_paper": m / n_cit if n_cit else 0.0,
            "refs_per_paper": m / n if n else 0.0,
            "mean_total_refs_per_paper": tot / n if n else 0.0}


def impact(vals: list[float]) -> dict:
    v = np.array([x for x in vals if x is not None], dtype=float)
    q1, q3 = np.percentile(v, [25, 75])
    return {"n": int(len(v)), "median": float(np.median(v)), "q25": float(q1), "q75": float(q3),
            "mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "pct_ge_10": float(np.mean(v >= 10) * 100), "pct_ge_15": float(np.mean(v >= 15) * 100)}


def mw(a: list[float], b: list[float]) -> dict:
    a = np.array([x for x in a if x is not None], dtype=float)
    b = np.array([x for x in b if x is not None], dtype=float)
    r = mannwhitneyu(a, b, alternative="two-sided")
    return {"U": float(r.statistic), "p": float(r.pvalue), "A": float(r.statistic) / (len(a) * len(b)),
            "n1": int(len(a)), "n2": int(len(b))}


def write_csv(path: Path, rows: list[dict]) -> None:
    cols: list[str] = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6e}" if (k == "p" or k.endswith("_p")) and isinstance(v, float)
                            else f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"Wrote {path}", flush=True)


def oa(lk: dict, works: list[dict], key: str = "oa_2yr") -> list[float]:
    return [lk[w["wid"]].get(key) for w in works]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> dict:
    W = load_works()
    LK = impact_lookup()
    summary: dict = {}
    pairs = [("aging", "catalytic"), ("aging", "battery"), ("catalytic", "battery")]

    # ---- 1. similarity decomposition --------------------------------------------------
    sm = {f: prevalence(W[f], amo.METHODS_C) for f in FL}
    so = {f: prevalence(W[f], amo.OBJECTS_C) for f in FL}
    sims = all_sims(sm, so, pairs)
    rows = []
    for key, label, kind, ids in ITEM_SETS:
        for a, b in pairs:
            s = sims[(key, f"{a}|{b}")]
            rows.append({"item_set": key, "item_set_label": label, "n_items": len(ids), "pair": f"{a}|{b}", **s})
    mech = {}
    for a, b in pairs:
        pa, pb = sm[a]["mechanical"]["prevalence"], sm[b]["mechanical"]["prevalence"]
        dot = sims[("methods_all", f"{a}|{b}")]["dot"]
        mech[f"{a}|{b}"] = {"prevalence_a": pa, "prevalence_b": pb, "product": pa * pb,
                            "share_of_dot_product_pct": 100 * pa * pb / dot}
        rows.append({"item_set": "mechanical_contribution", "item_set_label": "Mechanical testing share of method dot product",
                     "n_items": 1, "pair": f"{a}|{b}", "prevalence_a": pa, "prevalence_b": pb,
                     "dot": dot, "share_of_dot_product_pct": 100 * pa * pb / dot})
    write_csv(OUT / "similarity_decomposition.csv", rows)
    summary["similarity_decomposition"] = {
        "prevalence_definition": "abstract-reported prevalence: papers whose reconstructed OpenAlex abstract matches the item / papers with a non-empty abstract",
        "polymer_families": POLYMER_FAMILIES, "physicochemical": PHYSCHEM,
        "results": {f"{k}|{p}": v for (k, p), v in sims.items()}, "mechanical_testing": mech}

    # ---- 2. citation breadth vs intensity ---------------------------------------------
    rows = []
    for a in FL:
        for b in FL:
            c = cross(W[a], W[b])
            rows.append({"citing_field": a, "cited_field": b, **c})
    write_csv(OUT / "citation_breadth_intensity.csv", rows)
    summary["citation_breadth_intensity"] = {f"{r['citing_field']}->{r['cited_field']}": r for r in rows}

    # ---- 3a. strict battery subset ------------------------------------------------------
    bat = W["battery"]
    strict = [w for w in bat if RE_BATTERY_STRICT.search(w["title_text"] + "\n" + w["abstract_text"])]
    strict_title = [w for w in bat if RE_BATTERY_STRICT.search(w["title_text"])]
    rows = []
    variants = {"battery_full": bat, "battery_strict": strict}
    for vname, ws in variants.items():
        imp = impact(oa(LK, ws))
        sci = impact(oa(LK, ws, "cites_doc_2yr"))
        r = {"variant": vname, "n_papers": len(ws), "n_with_abstract": sum(1 for w in ws if w["abstract_text"].strip()),
             "n_matched_in_title": sum(1 for w in ws if RE_BATTERY_STRICT.search(w["title_text"])),
             **{f"oa_{k}": v for k, v in imp.items()}, **{f"scimago_{k}": v for k, v in sci.items()}}
        for other in ("aging", "catalytic"):
            for scope in ("all", "excl_pds"):
                ow = [w for w in W[other] if scope == "all" or not LK[w["wid"]]["is_pds"]]
                t = mw(oa(LK, ow), oa(LK, ws))
                r[f"mw_{other}_{scope}_vs_variant_U"] = t["U"]; r[f"mw_{other}_{scope}_vs_variant_p"] = t["p"]
                r[f"mw_{other}_{scope}_vs_variant_A"] = t["A"]
        for other in ("aging", "catalytic"):
            c1, c2 = cross(ws, W[other]), cross(W[other], ws)
            r[f"variant_cites_{other}_paper_frac"] = c1["paper_frac"]; r[f"variant_cites_{other}_papers"] = c1["papers_citing"]
            r[f"variant_cites_{other}_refs"] = c1["matching_refs"]
            r[f"{other}_cites_variant_paper_frac"] = c2["paper_frac"]; r[f"{other}_cites_variant_papers"] = c2["papers_citing"]
            r[f"{other}_cites_variant_refs"] = c2["matching_refs"]
        smv, sov = prevalence(ws, amo.METHODS_C), prevalence(ws, amo.OBJECTS_C)
        for other in ("aging", "catalytic"):
            for key, label, kind, ids in ITEM_SETS:
                s = sim(sm[other] if kind == "method" else so[other], smv if kind == "method" else sov, ids)
                r[f"{key}_{other}_cosine"] = s["cosine"]; r[f"{key}_{other}_weighted_jaccard"] = s["weighted_jaccard"]
                r[f"{key}_{other}_set_jaccard"] = s["set_jaccard"]
        rows.append(r)
    write_csv(OUT / "sensitivity_battery_strict.csv", rows)
    summary["battery_strict"] = {"regex": RE_BATTERY_STRICT.pattern, "search_fields": "title OR reconstructed abstract",
                                 "n_full": len(bat), "n_strict": len(strict), "n_strict_title_only": len(strict_title),
                                 "rows": rows}

    # ---- 3b. aging–recycling boundary audit ---------------------------------------------
    aging = W["aging"]
    flagged = [w for w in aging if RE_BOUNDARY_SCAN.search(w["title_text"] + "\n" + w["abstract_text"])]
    # v2: the v1 manual classification does not cover the new random sample. Conservative automatic rule:
    # every flagged aging paper is treated as a boundary paper (B) and removed in the sensitivity variant.
    BOUNDARY_MANUAL.clear()
    for w in flagged:
        BOUNDARY_MANUAL[w["wid"]] = ("B", "v2 auto-flag (title or abstract matches recycling-boundary scan)")
    cat_ids = {w["wid"] for w in W["catalytic"]}
    arows = []
    for w in sorted(flagged, key=lambda x: (BOUNDARY_MANUAL[x["wid"]][0], x["publication_year"], x["wid"])):
        cls, note = BOUNDARY_MANUAL[w["wid"]]
        txt = w["title_text"] + "\n" + w["abstract_text"]
        arows.append({"openalex_id": w["wid"], "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                      "year": w["publication_year"], "journal": LK[w["wid"]]["journal"],
                      "openalex_2yr": LK[w["wid"]]["oa_2yr"], "title": w["title_text"],
                      "matched_terms": "; ".join(sorted({m.group(0).lower() for m in RE_BOUNDARY_SCAN.finditer(txt)})),
                      "has_abstract": bool(w["abstract_text"].strip()), "class": cls, "manual_note": note,
                      "refs_to_catalytic_sample": len(w["refs"] & cat_ids),
                      "cited_by_catalytic_papers": sum(1 for c in W["catalytic"] if w["wid"] in c["refs"])})
    write_csv(OUT / "aging_recycling_boundary_audit.csv", arows)
    B = {r["openalex_id"] for r in arows if r["class"] == "B"}
    M = {r["openalex_id"] for r in arows if r["class"] == "M"}
    rows = []
    for vname, ws in (("aging_full", aging), ("aging_excl_boundary_B", [w for w in aging if w["wid"] not in B]),
                      ("aging_excl_B_and_M", [w for w in aging if w["wid"] not in B | M]),
                      ("aging_boundary_B_only", [w for w in aging if w["wid"] in B])):
        imp = impact(oa(LK, ws))
        r = {"variant": vname, "n_papers": len(ws), "n_with_abstract": sum(1 for w in ws if w["abstract_text"].strip()),
             "n_pds": sum(1 for w in ws if LK[w["wid"]]["is_pds"]), **{f"oa_{k}": v for k, v in imp.items()}}
        if vname != "aging_boundary_B_only":
            for other in ("catalytic", "battery"):
                t = mw(oa(LK, ws), oa(LK, W[other]))
                r[f"mw_vs_{other}_U"] = t["U"]; r[f"mw_vs_{other}_p"] = t["p"]; r[f"mw_vs_{other}_A"] = t["A"]
            wsx = [w for w in ws if not LK[w["wid"]]["is_pds"]]
            cx = [w for w in W["catalytic"] if not LK[w["wid"]]["is_pds"]]
            imx = impact(oa(LK, wsx)); t = mw(oa(LK, wsx), oa(LK, cx))
            r.update({"oa_exclPDS_median": imx["median"], "oa_exclPDS_pct_ge_15": imx["pct_ge_15"],
                      "mw_exclPDS_vs_catalytic_U": t["U"], "mw_exclPDS_vs_catalytic_p": t["p"],
                      "mw_exclPDS_vs_catalytic_A": t["A"]})
        c1, c2 = cross(ws, W["catalytic"]), cross(W["catalytic"], ws)
        r.update({"variant_cites_catalytic_paper_frac": c1["paper_frac"], "variant_cites_catalytic_papers": c1["papers_citing"],
                  "variant_cites_catalytic_refs": c1["matching_refs"], "variant_cites_catalytic_ref_frac": c1["ref_frac"],
                  "catalytic_cites_variant_paper_frac": c2["paper_frac"], "catalytic_cites_variant_papers": c2["papers_citing"],
                  "catalytic_cites_variant_refs": c2["matching_refs"], "catalytic_cites_variant_ref_frac": c2["ref_frac"]})
        if vname != "aging_boundary_B_only":
            smv, sov = prevalence(ws, amo.METHODS_C), prevalence(ws, amo.OBJECTS_C)
            for key, label, kind, ids in ITEM_SETS:
                s = sim(smv if kind == "method" else sov, sm["catalytic"] if kind == "method" else so["catalytic"], ids)
                r[f"{key}_catalytic_cosine"] = s["cosine"]; r[f"{key}_catalytic_weighted_jaccard"] = s["weighted_jaccard"]
                r[f"{key}_catalytic_set_jaccard"] = s["set_jaccard"]
        rows.append(r)
    write_csv(OUT / "sensitivity_aging_boundary.csv", rows)
    summary["aging_boundary"] = {"scan_regex": RE_BOUNDARY_SCAN.pattern, "n_flagged": len(flagged),
                                 "n_B": len(B), "n_M": len(M), "n_N": len(flagged) - len(B) - len(M), "rows": rows}

    # ---- 4a. abstract-availability bias --------------------------------------------------
    rows = []
    for f in FL:
        wa = [w for w in W[f] if w["abstract_text"].strip()]
        wn = [w for w in W[f] if not w["abstract_text"].strip()]
        for var, get in (("publication_year", lambda w: float(w["publication_year"])),
                         ("openalex_2yr", lambda w: LK[w["wid"]]["oa_2yr"]),
                         ("cited_by_count", lambda w: float(w.get("cited_by_count") or 0))):
            va = [x for x in map(get, wa) if x is not None]; vn = [x for x in map(get, wn) if x is not None]
            t = mw(va, vn)
            rows.append({"field": f, "variable": var, "n_with_abstract": len(va), "n_without_abstract": len(vn),
                         "median_with": float(np.median(va)), "median_without": float(np.median(vn)),
                         "mean_with": float(np.mean(va)), "mean_without": float(np.mean(vn)),
                         "U": t["U"], "p": t["p"], "A": t["A"]})
        pds_a = sum(1 for w in wa if LK[w["wid"]]["is_pds"]); pds_n = sum(1 for w in wn if LK[w["wid"]]["is_pds"])
        rows.append({"field": f, "variable": "share_in_PDS_pct", "n_with_abstract": len(wa), "n_without_abstract": len(wn),
                     "median_with": "", "median_without": "", "mean_with": 100 * pds_a / len(wa), "mean_without": 100 * pds_n / len(wn),
                     "U": "", "p": "", "A": ""})
    write_csv(OUT / "abstract_availability_bias.csv", rows)
    summary["abstract_availability_bias"] = rows

    # ---- 4b. article vs review --------------------------------------------------------------
    rows = []
    art = {f: [w for w in W[f] if w.get("type") != "review"] for f in FL}
    for f in FL:
        imp_all, imp_art = impact(oa(LK, W[f])), impact(oa(LK, art[f]))
        rev = [w for w in W[f] if w.get("type") == "review"]
        r = {"field": f, "n_papers": len(W[f]), "n_article": len(art[f]), "n_review": len(rev),
             "review_pct": 100 * len(rev) / len(W[f]),
             "median_all": imp_all["median"], "median_articles_only": imp_art["median"],
             "pct_ge_15_all": imp_all["pct_ge_15"], "pct_ge_15_articles_only": imp_art["pct_ge_15"],
             "mean_articles_only": imp_art["mean"], "median_reviews": impact(oa(LK, rev))["median"] if rev else ""}
        rows.append(r)
    for a, b in pairs:
        t = mw(oa(LK, art[a]), oa(LK, art[b]))
        rows.append({"field": f"{a}|{b}", "mw_articles_only_U": t["U"], "mw_articles_only_p": t["p"],
                     "mw_articles_only_A": t["A"], "n1": t["n1"], "n2": t["n2"]})
    write_csv(OUT / "article_review_split.csv", rows)
    summary["article_review_split"] = rows

    # ---- 5. case studies ---------------------------------------------------------------------
    byid = {w["wid"]: w for f in FL for w in W[f]}
    fid = {f: {w["wid"] for w in W[f]} for f in FL}
    rows = []
    for c in CASES:
        ids = c["works"]
        if not all(i in byid for i in ids):
            print("  case study not in v2 sample, skipped:", c["case"], ids); continue
        for k, wid in enumerate(ids):
            w = byid[wid]; other = ids[1 - k]; lk = LK[wid]
            au = [a["author"]["display_name"] for a in w["authorships"]]
            rows.append({
                "case": c["case"], "polymer": c["polymer"], "shared_pathway": c["pathway"], "openalex_id": wid,
                "community": w["field"], "first_author": au[0] if au else "", "n_authors": len(au),
                "authors": "; ".join(au), "year": w["publication_year"],
                "doi": (w.get("doi") or "").replace("https://doi.org/", ""), "title": w["title_text"],
                "journal": lk["journal"], "openalex_2yr": lk["oa_2yr"], "scimago_cites_doc_2yr": lk["cites_doc_2yr"],
                "cited_by_count": w.get("cited_by_count"), "has_abstract": bool(w["abstract_text"].strip()),
                "cites_partner": other in w["refs"], "cited_by_partner": wid in byid[other]["refs"],
                **{f"refs_to_{f}_sample": len(w["refs"] & fid[f]) for f in FL},
            })
    write_csv(OUT / "case_studies.csv", rows)
    summary["case_studies"] = rows

    s_path = OUT / "summary.json"
    full = json.loads(s_path.read_text(encoding="utf-8"))
    full["sensitivity_v3"] = summary
    s_path.write_text(json.dumps(full, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Updated", s_path, flush=True)

    # console checkpoints
    ag = sims[("objects_polymer_families", "aging|catalytic")]; ph = sims[("objects_physicochemical", "aging|catalytic")]
    print(f"  polymer families A–C cosine={ag['cosine']:.3f}  physicochemical A–C cosine={ph['cosine']:.3f}  "
          f"mechanical share of A–C method dot={mech['aging|catalytic']['share_of_dot_product_pct']:.1f}%")
    print(f"  strict battery subset: {len(strict)}/{len(bat)}; boundary B={len(B)}, M={len(M)} of {len(flagged)} flagged")
    return summary


if __name__ == "__main__":
    main()
