#!/usr/bin/env python3
"""Journal-impact comparison using medians and percentiles only (no means).

Outputs (results/):
  impact_percentiles.csv     P10/P25/P50/P75/P90 and >=10 / >=15 shares
  impact_pds_equivalence.csv PDS percentile in Polymer aging and the same-percentile value and
                                nearest journals in Chemical recycling and Battery aging
  impact_reference_journals.csv percentile position of PDS and Macromolecules in every community
  impact_pool.csv            full qualifying pool (not sample) percentiles
  impact_abstract.csv        abstract-available subset sensitivity
"""
from __future__ import annotations
import csv, json
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu
import analyze_journal_impact as aji

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
POOLDIR = ROOT / "data" / "snapshot"
F = ["aging", "catalytic", "battery"]
NAME = {"aging": "Polymer aging", "catalytic": "Chemical recycling", "battery": "Battery aging"}
PDS = aji.PDS_ISSN
MACRO = "0024-9297"
QS = (10, 25, 50, 75, 90)


def vda(a, b):
    a = np.asarray(a); b = np.asarray(b)
    gt = (a[:, None] > b[None, :]).sum(); eq = (a[:, None] == b[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(a) * len(b)))


def mw(a, b):
    u, p = mannwhitneyu(a, b, alternative="two-sided")
    return {"U": float(u), "p": float(p), "A": vda(a, b), "n1": len(a), "n2": len(b)}


def pct_block(v, x):
    v = np.asarray(v); n = v.size
    lt = int(np.sum(v < x - 1e-9)); eq = int(np.sum(np.abs(v - x) < 1e-9))
    return {"n": n, "n_lt": lt, "n_eq": eq, "p_lt": 100 * lt / n, "p_le": 100 * (lt + eq) / n,
            "p_mid": 100 * (lt + 0.5 * eq) / n}


def describe(v):
    v = np.asarray(v, float)
    d = {f"p{q}": float(np.percentile(v, q)) for q in QS}
    d.update(n=int(v.size), pct_ge_10=100 * float(np.mean(v >= 10)), pct_ge_15=100 * float(np.mean(v >= 15)))
    return d


def sample_papers():
    papers = aji.load_papers()
    sources = aji.load_oa_sources(fetch=False)
    scimago = aji.load_scimago()
    return aji.attach_metrics(papers, sources, scimago), sources, scimago


def load_pool(sources_extra):
    rows = []
    for f in F:
        for line in (POOLDIR / f"pool_{f}.jsonl").read_text().splitlines():
            w = json.loads(line); src = (w.get("primary_location") or {}).get("source") or {}
            rows.append({"field": f, "id": w["id"], "cited": w.get("cited_by_count") or 0, "year": w.get("publication_year"),
                         "journal": src.get("display_name") or "(unknown)", "issn_l": src.get("issn_l"),
                         "is_pds": src.get("issn_l") == PDS, "in_sample": w.get("in_sample"),
                         "has_abs": bool(w.get("abstract_inverted_index"))})
    for r in rows:
        s = sources_extra.get(r["issn_l"]) if r["issn_l"] else None
        r["oa_2yr"] = aji.oa_2yr_or_missing(s) if s else None
    return rows


def pool_sources(pool_issns):
    cache_p = OUT / "openalex_sources_pool.json"
    by = {}
    for p in (OUT / "openalex_sources.json", cache_p):
        if p.exists():
            for rec in json.loads(p.read_text()):
                for v in [rec.get("issn_l"), rec.get("_matched_issn_l"), *(rec.get("issn") or [])]:
                    if v and "error" not in rec: by[v] = rec
    missing = sorted(i for i in pool_issns if i not in by)
    if missing:
        fetched = aji.fetch_openalex_sources(missing)
        old = json.loads(cache_p.read_text()) if cache_p.exists() else []
        cache_p.write_text(json.dumps(old + fetched, ensure_ascii=False, indent=1))
        for rec in fetched:
            if "error" in rec: continue
            for v in [rec.get("issn_l"), rec.get("_matched_issn_l"), *(rec.get("issn") or [])]:
                if v: by[v] = rec
    return by


def vals(rows, f, excl=False):
    return np.array([r["oa_2yr"] for r in rows if r["field"] == f and r.get("oa_2yr") is not None
                     and not (excl and r["is_pds"])], float)


def equivalence(rows, pds_val, excl):
    """PDS percentile in Polymer aging (midpoint of tied block), same percentile elsewhere, nearest journals."""
    base = vals(rows, "aging", excl)
    blk = pct_block(base, pds_val)
    out = []
    for f in F:
        v = vals(rows, f, excl)
        y = float(np.percentile(v, blk["p_mid"]))
        js = {}
        for r in rows:
            if r["field"] != f or r.get("oa_2yr") is None or (excl and r["is_pds"]): continue
            k = r["issn_l"] or r["journal"]
            js.setdefault(k, {"journal": r["journal"], "issn_l": r["issn_l"], "v": r["oa_2yr"], "n": 0})["n"] += 1
        near = sorted(js.values(), key=lambda j: (abs(j["v"] - y), -j["n"], j["journal"]))[:3]
        out.append({"scope": "excl_PDS" if excl else "all", "community": NAME[f], "n_with_metric": int(v.size),
                    "pds_value": pds_val, "pds_pct_lt": blk["p_lt"], "pds_pct_le": blk["p_le"], "pds_pct_mid": blk["p_mid"],
                    "value_at_pct": y,
                    **{f"nearest{i+1}": f"{j['journal']} ({j['v']:.1f}; n={j['n']})" for i, j in enumerate(near)}})
    return out


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("Wrote", path)


def main():
    papers, sources, _ = sample_papers()
    pds_val = aji.oa_2yr_or_missing(sources[PDS]); mac_val = aji.oa_2yr_or_missing(sources[MACRO])
    res = {"pds_2yr": pds_val, "macromolecules_2yr": mac_val}
    # 1. percentiles
    rows = []
    for excl in (False,):
        for f in F:
            rows.append({"metric": "openalex_2yr", "scope": "excl_PDS" if excl else "all", "community": NAME[f],
                         **describe(vals(papers, f, excl))})
        for key in ("cites_doc_2yr",):
            for f in F:
                v = np.array([p[key] for p in papers if p["field"] == f and p.get(key) is not None
                              and not (excl and p["is_pds"])], float)
                rows.append({"metric": "scimago_cites_doc_2yr", "scope": "excl_PDS" if excl else "all",
                             "community": NAME[f], **describe(v)})
    write(OUT / "impact_percentiles.csv", rows); res["percentiles"] = rows
    # 2. equivalence
    eq = equivalence(papers, pds_val, False)
    write(OUT / "impact_pds_equivalence.csv", eq); res["equivalence"] = eq
    # 3. reference journals
    ref = []
    for nm, val in (("Polymer Degradation and Stability", pds_val), ("Macromolecules", mac_val)):
        for f in F:
            b = pct_block(vals(papers, f), val)
            ref.append({"journal": nm, "value": val, "community": NAME[f], "pct_lt": b["p_lt"], "pct_le": b["p_le"],
                        "pct_mid": b["p_mid"], "community_median": float(np.median(vals(papers, f)))})
    write(OUT / "impact_reference_journals.csv", ref); res["reference_journals"] = ref
    # 4. pool-level and abstract subset
    issns = set()
    for f in F:
        for line in (POOLDIR / f"pool_{f}.jsonl").read_text().splitlines():
            s = (json.loads(line).get("primary_location") or {}).get("source") or {}
            if s.get("issn_l"): issns.add(s["issn_l"])
    by = pool_sources(issns)
    pool = load_pool(by)
    prow = []
    for excl in (False,):
        for f in F:
            v = vals(pool, f, excl); nf = sum(1 for r in pool if r["field"] == f and not (excl and r["is_pds"]))
            prow.append({"scope": "excl_PDS" if excl else "all", "community": NAME[f], "n_pool": nf,
                         "coverage_pct": 100 * v.size / nf, **describe(v)})
    tests = []
    for excl in (False,):
        for a, b in (("aging", "catalytic"), ("aging", "battery"), ("catalytic", "battery")):
            t = mw(vals(pool, a, excl), vals(pool, b, excl))
            tests.append({"scope": "excl_PDS" if excl else "all", "pair": f"{NAME[a]} vs {NAME[b]}", **t})
    write(OUT / "impact_pool.csv", prow); write(OUT / "impact_pool_tests.csv", tests)
    res["pool"] = prow; res["pool_tests"] = tests
    # abstract-available subset (sample)
    abs_ids = {r["id"].rsplit("/", 1)[-1] for r in pool if r["has_abs"]}
    arow = []
    for sub in ("all", "with_abstract", "without_abstract"):
        for f in F:
            ps = [p for p in papers if p["field"] == f and p.get("oa_2yr") is not None]
            if sub == "with_abstract": ps = [p for p in ps if p["openalex_work_id"] in abs_ids]
            if sub == "without_abstract": ps = [p for p in ps if p["openalex_work_id"] not in abs_ids]
            if not ps: continue
            v = [p["oa_2yr"] for p in ps]
            arow.append({"subset": sub, "community": NAME[f], "pds_share_pct": 100 * np.mean([p["is_pds"] for p in ps]),
                         **describe(v)})
    atests = []
    for a, b in (("aging", "catalytic"), ("aging", "battery"), ("catalytic", "battery")):
        va = [p["oa_2yr"] for p in papers if p["field"] == a and p.get("oa_2yr") is not None and p["openalex_work_id"] in abs_ids]
        vb = [p["oa_2yr"] for p in papers if p["field"] == b and p.get("oa_2yr") is not None and p["openalex_work_id"] in abs_ids]
        atests.append({"subset": "with_abstract", "pair": f"{NAME[a]} vs {NAME[b]}", **mw(va, vb)})
    write(OUT / "impact_abstract.csv", arow); write(OUT / "impact_abstract_tests.csv", atests)
    res["abstract"] = arow; res["abstract_tests"] = atests
    (OUT / "impact.json").write_text(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    main()
