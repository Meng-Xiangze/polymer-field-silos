#!/usr/bin/env python3
"""Unified-year journal impact statistics for the three polymer-field samples.

Primary metric
--------------
OpenAlex Sources ``summary_stats.2yr_mean_citedness``. In 2026 this is defined
as citations received in **2025** by the source's works published in **2023 and
2024**, divided by the number of those works (OpenAlex documentation, updated
2026-11-17 / 2026-11-26). The window advances every 1 January, so every journal
is scored on the same 2-year window. It is a journal-impact-factor-style mean
citedness; unlike Clarivate JIF the denominator includes every work except peer
reviews, not only articles and reviews.

Source-level ``counts_by_year.cited_by_count`` cannot reconstruct this window
(it counts citations received in that year to works of *any* publication year),
so it is cached for provenance but is not used as an impact factor.

A value of 0.0 is treated as *missing* when the source has no 2023–2024 works
(the official denominator is empty). Chem Circularity (ISSN 3051-2948) is the
only such case in this sample.

Secondary metrics (not JIF, not CiteScore)
------------------------------------------
SCImago Journal & Country Rank **2025**: SJR and “Citations / Doc. (2years)”.
These are official SCImago/Scopus-derived indicators, *not* Elsevier CiteScore
(4-year) and *not* Clarivate Journal Impact Factor, neither of which is
available here as a complete official public file. Unmatched journals are left
blank; coverage is reported honestly.

Offline
-------
Reads ``results/openalex_sources.json`` and ``results/scimago_2025_matched.csv``.
No network calls unless invoked with ``--fetch``.

Re-run (from the repository root):
    python analyze_journal_impact.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib import font_manager
from scipy.stats import mannwhitneyu

import analyze_overlap as ao
from journal_style import FIELD_COLORS, OKABE, community_label_map, panel_label, setup_style, thin_spines

ROOT = ao.ROOT
OUT = ao.OUT
SNAP = ROOT / "data" / "snapshot"
FIELD_ORDER = ao.FIELD_ORDER
QUERIES = ao.QUERIES
V2 = True  # v2: legacy hard-coded anchor tables and figures are replaced by impact_stats.py
PDS_ISSN = "0141-3910"
PDS_NAME = "Polymer Degradation and Stability"
OA_CACHE = OUT / "openalex_sources.json"
SCIMAGO_MATCHED = OUT / "scimago_2025_matched.csv"
WINDOW_LABEL = "2025 cites to 2023–2024 works"
OA_METRIC = "openalex_2yr_mean_citedness"
TIERS = [("<5", 0, 5), ("5–10", 5, 10), ("10–15", 10, 15), ("≥15", 15, None)]


def norm_issn(s: str | None) -> str | None:
    """Normalise an ISSN, restoring leading zeros stripped by some CSV exports."""
    s = re.sub(r"[^0-9Xx]", "", s or "").upper()
    if not s:
        return None
    if s.endswith("X"):
        return s[:-1].zfill(7) + "X"
    if s.isdigit():
        return s.zfill(8)
    return s


def hyphenate(issn8: str | None) -> str | None:
    if not issn8 or len(issn8) != 8:
        return issn8
    return issn8[:4] + "-" + issn8[4:]


def parse_num(s) -> float | None:
    if s is None or str(s).strip() in ("", "-", "NA", "nan"):
        return None
    return float(str(s).strip().replace(",", ".").replace(" ", ""))


def works_in_years(source: dict, years: set[int]) -> int:
    n = 0
    for row in source.get("counts_by_year") or []:
        if int(row.get("year") or 0) in years:
            n += int(row.get("works_count") or 0)
    return n


def oa_2yr_or_missing(source: dict) -> float | None:
    """Return 2yr_mean_citedness, or None if the 2023–2024 denominator is empty."""
    ss = source.get("summary_stats") or {}
    raw = ss.get("2yr_mean_citedness")
    if raw is None:
        return None
    val = float(raw)
    if val == 0.0 and works_in_years(source, {2023, 2024}) == 0:
        return None
    return val


def load_papers() -> list[dict]:
    rows = []
    for f in FIELD_ORDER:
        path = SNAP / f"works_{f}.jsonl"
        if not path.exists():
            raise FileNotFoundError(f"Missing snapshot: {path}. Download the frozen snapshot from Zenodo (https://doi.org/10.5281/zenodo.24708400) and decompress it into data/snapshot/.")
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            w = json.loads(line)
            src = (w.get("primary_location") or {}).get("source") or {}
            rows.append(
                {
                    "field": f,
                    "openalex_work_id": (w.get("id") or "").rsplit("/", 1)[-1],
                    "journal": (src.get("display_name") or "").strip() or "(unknown)",
                    "issn_l": src.get("issn_l"),
                    "is_pds": src.get("issn_l") == PDS_ISSN,
                }
            )
    return rows


def load_oa_sources(fetch: bool = False) -> dict[str, dict]:
    papers_issns = {p["issn_l"] for p in load_papers() if p["issn_l"]}
    cache: list[dict] = []
    if OA_CACHE.exists():
        cache = json.loads(OA_CACHE.read_text(encoding="utf-8"))
    by_any: dict[str, dict] = {}
    for rec in cache:
        for val in [rec.get("issn_l"), rec.get("_matched_issn_l"), *((rec.get("issn") or []))]:
            if val:
                by_any[val] = rec
    missing = [i for i in papers_issns if i not in by_any]
    if missing and fetch:
        fetched = fetch_openalex_sources(sorted(papers_issns))
        OA_CACHE.write_text(json.dumps(fetched, ensure_ascii=False, indent=2), encoding="utf-8")
        by_any = {}
        for rec in fetched:
            for val in [rec.get("issn_l"), rec.get("_matched_issn_l"), *((rec.get("issn") or []))]:
                if val:
                    by_any[val] = rec
        missing = [i for i in papers_issns if i not in by_any]
    if missing:
        raise SystemExit(
            f"OpenAlex source cache missing {len(missing)} ISSN(s), e.g. {missing[:5]}. "
            "Rerun with --fetch (requires network)."
        )
    return by_any


def fetch_openalex_sources(issns: list[str]) -> list[dict]:
    """List-by-ISSN filter (not search). Used only with --fetch."""
    import time
    from urllib.parse import quote
    import requests

    sess = requests.Session()
    sess.headers.update(
        {
            "User-Agent": "polymer-overlap bibliometric analysis (reproducible sampling study)",
            "Accept": "application/json",
        }
    )
    cache: dict[str, dict] = {}
    batch_size = 40
    for i in range(0, len(issns), batch_size):
        batch = issns[i : i + batch_size]
        filt = "issn:" + "|".join(batch)
        url = (
            "https://api.openalex.org/sources?filter="
            + quote(filt, safe=":|,")
            + "&per-page=50&select=id,display_name,issn_l,issn,summary_stats,counts_by_year,"
            "works_count,cited_by_count,updated_date,type"
        )
        import os
        key = os.environ.get("OPENALEX_API_KEY", "")
        for _att in range(8):
            r = sess.get(url, params={"api_key": key} if key else None, timeout=60)
            if r.status_code == 429:
                time.sleep(min(120, 10 * 2 ** _att)); continue
            break
        r.raise_for_status()
        for src in r.json().get("results") or []:
            cache[src.get("issn_l") or src.get("id")] = src
        time.sleep(0.2)
    by_any: dict[str, dict] = {}
    for rec in cache.values():
        for val in [rec.get("issn_l"), *((rec.get("issn") or []))]:
            if val:
                by_any[val] = rec
    out = []
    for issn in issns:
        rec = by_any.get(issn)
        if rec:
            item = dict(rec)
            item["_matched_issn_l"] = issn
            out.append(item)
        else:
            out.append({"issn_l": issn, "_matched_issn_l": issn, "error": "not found"})
    return out


def build_scimago_matched(raw_path: Path) -> list[dict]:
    text = raw_path.read_text(encoding="utf-8-sig")
    rows = list(csv.DictReader(text.splitlines(), delimiter=";"))
    by_issn: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        for part in re.split(r"[,;]", r.get("Issn") or ""):
            n = norm_issn(part)
            if n:
                by_issn[n].append(r)

    sources = json.loads(OA_CACHE.read_text(encoding="utf-8"))
    matched = []
    for s in sources:
        issn = s.get("_matched_issn_l") or s.get("issn_l")
        cands = [issn, *((s.get("issn") or []))]
        hits, seen = [], set()
        for i in cands:
            n = norm_issn(i)
            for rec in by_issn.get(n or "", []):
                if rec["Sourceid"] not in seen:
                    seen.add(rec["Sourceid"])
                    hits.append(rec)
        if not hits:
            continue
        rec = hits[0]
        matched.append(
            {
                "issn_l": issn,
                "journal": s.get("display_name") or "",
                "scimago_title": rec.get("Title") or "",
                "scimago_sourceid": rec.get("Sourceid") or "",
                "scimago_year": 2025,
                "scimago_sjr": parse_num(rec.get("SJR")),
                "scimago_cites_per_doc_2yr": parse_num(rec.get("Citations / Doc. (2years)")),
                "scimago_sjr_best_quartile": rec.get("SJR Best Quartile") or "",
                "scimago_h_index": parse_num(rec.get("H index")),
                "source": (
                    "SCImago Journal & Country Rank 2025; ISSN leading zeros restored; "
                    "values verified against scimagojr.com for Nature, Nature Reviews "
                    "Molecular Cell Biology, and Ca-A Cancer Journal for Clinicians"
                ),
            }
        )
    return matched


def load_scimago() -> dict[str, dict]:
    if not SCIMAGO_MATCHED.exists():
        # Build from a local official/mirrored export if the caller provided one.
        for cand in (
            ROOT / "data" / "scimagojr_2025.csv",
        ):
            if cand.exists() and cand.stat().st_size > 100_000:
                rows = build_scimago_matched(cand)
                with SCIMAGO_MATCHED.open("w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                    w.writeheader()
                    w.writerows(rows)
                break
    if not SCIMAGO_MATCHED.exists():
        raise SystemExit(SCIMAGO_MISSING_MSG)
    out: dict[str, dict] = {}
    with SCIMAGO_MATCHED.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["issn_l"]] = row
    return out


SCIMAGO_MISSING_MSG = (
    "\nSCImago 2025 data not found.\n"
    "SCImago Journal & Country Rank data are not redistributed with this repository.\n"
    "  1. Open https://www.scimagojr.com/journalrank.php, set Year = 2025, keep all other\n"
    "     filters at their defaults (all subject areas, all categories, all regions, all types)\n"
    "     and click 'Download data' to save the semicolon-separated export.\n"
    "  2. Save it unchanged as data/scimagojr_2025.csv.\n"
    "  3. Re-run the script. results/scimago_2025_matched.csv is then built automatically\n"
    "     (matching on ISSN-L, see README, section 'SCImago data').\n"
    "Steps that use only OpenAlex data (Figures 1-3) do not need this file.\n"
)


def scimago_available() -> bool:
    cand = ROOT / "data" / "scimagojr_2025.csv"
    return SCIMAGO_MATCHED.exists() or (cand.exists() and cand.stat().st_size > 100_000)


def describe(vals: np.ndarray) -> dict:
    if len(vals) == 0:
        return {
            "n": 0,
            "n_with_metric": 0,
            "coverage_pct": 0.0,
            "median": None,
            "q25": None,
            "q75": None,
            "iqr": None,
            "mean": None,
            "sd": None,
            "min": None,
            "max": None,
            "pct_ge_10": None,
            "pct_ge_15": None,
            "n_ge_10": 0,
            "n_ge_15": 0,
            "tier_pct": {lab: None for lab, *_ in TIERS},
        }
    q25 = float(np.percentile(vals, 25))
    q75 = float(np.percentile(vals, 75))
    tier_pct = {}
    for lab, lo, hi in TIERS:
        if hi is None:
            tier_pct[lab] = float(np.mean(vals >= lo) * 100.0)
        else:
            tier_pct[lab] = float(np.mean((vals >= lo) & (vals < hi)) * 100.0)
    return {
        "n": int(len(vals)),
        "n_with_metric": int(len(vals)),
        "median": float(np.median(vals)),
        "q25": q25,
        "q75": q75,
        "iqr": q75 - q25,
        "mean": float(np.mean(vals)),
        "sd": float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0,
        "min": float(np.min(vals)),
        "max": float(np.max(vals)),
        "pct_ge_10": float(np.mean(vals >= 10) * 100.0),
        "pct_ge_15": float(np.mean(vals >= 15) * 100.0),
        "n_ge_10": int(np.sum(vals >= 10)),
        "n_ge_15": int(np.sum(vals >= 15)),
        "tier_pct": tier_pct,
    }


def mw_u(a: np.ndarray, b: np.ndarray) -> dict:
    if len(a) == 0 or len(b) == 0:
        return {"U": None, "p": None, "n1": int(len(a)), "n2": int(len(b))}
    res = mannwhitneyu(a, b, alternative="two-sided")
    return {"U": float(res.statistic), "p": float(res.pvalue), "n1": int(len(a)), "n2": int(len(b))}


def stars(p: float | None) -> str:
    if p is None:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "n.s."


def paper_values(papers: list[dict], sources: dict, key: str = "oa_2yr") -> dict[str, dict[str, np.ndarray]]:
    """Return {field: {"all": array, "excl_pds": array}} for a paper-level metric."""
    buckets = {f: {"all": [], "excl_pds": []} for f in FIELD_ORDER}
    for p in papers:
        val = p.get(key)
        if val is None:
            continue
        buckets[p["field"]]["all"].append(val)
        if not p["is_pds"]:
            buckets[p["field"]]["excl_pds"].append(val)
    return {
        f: {k: np.array(v, dtype=float) for k, v in d.items()} for f, d in buckets.items()
    }


def attach_metrics(papers: list[dict], sources: dict, scimago: dict) -> list[dict]:
    for p in papers:
        src = sources.get(p["issn_l"]) if p["issn_l"] else None
        p["oa_2yr"] = oa_2yr_or_missing(src) if src else None
        p["oa_h_index"] = (src.get("summary_stats") or {}).get("h_index") if src else None
        p["oa_i10_index"] = (src.get("summary_stats") or {}).get("i10_index") if src else None
        p["oa_source_id"] = (src.get("id") or "").rsplit("/", 1)[-1] if src else None
        p["oa_updated_date"] = src.get("updated_date") if src else None
        if src and p["oa_2yr"] is None and (src.get("summary_stats") or {}).get("2yr_mean_citedness") == 0.0:
            p["oa_note"] = "2yr_mean_citedness undefined (no 2023–2024 works)"
        else:
            p["oa_note"] = ""
        sci = scimago.get(p["issn_l"] or "")
        if sci:
            p["sjr"] = parse_num(sci.get("scimago_sjr"))
            p["cites_doc_2yr"] = parse_num(sci.get("scimago_cites_per_doc_2yr"))
            p["sjr_quartile"] = sci.get("scimago_sjr_best_quartile") or ""
        else:
            p["sjr"] = None
            p["cites_doc_2yr"] = None
            p["sjr_quartile"] = ""
    return papers


def journal_rows(papers: list[dict], sources: dict, scimago: dict) -> list[dict]:
    counts = defaultdict(lambda: {f: 0 for f in FIELD_ORDER})
    names = {}
    for p in papers:
        issn = p["issn_l"] or p["journal"]
        counts[issn][p["field"]] += 1
        names[issn] = p["journal"]
    rows = []
    for issn, cnt in sorted(names.items(), key=lambda kv: (-sum(counts[kv[0]].values()), kv[1])):
        src = sources.get(issn) if issn else None
        sci = scimago.get(issn, {})
        oa_val = oa_2yr_or_missing(src) if src else None
        raw = (src.get("summary_stats") or {}).get("2yr_mean_citedness") if src else None
        note = ""
        if src and oa_val is None and raw == 0.0:
            note = "2yr_mean_citedness undefined (no 2023–2024 works)"
        n = counts[issn]
        rows.append(
            {
                "journal": names[issn],
                "issn_l": issn if issn and re.search(r"\d", issn) else "",
                "openalex_source_id": (src.get("id") or "").rsplit("/", 1)[-1] if src else "",
                "openalex_2yr_mean_citedness": "" if oa_val is None else f"{oa_val:.2f}",
                "openalex_2yr_window": WINDOW_LABEL,
                "openalex_h_index": (src.get("summary_stats") or {}).get("h_index") if src else "",
                "openalex_i10_index": (src.get("summary_stats") or {}).get("i10_index") if src else "",
                "openalex_updated_date": (src.get("updated_date") or "") if src else "",
                "n_aging": n["aging"],
                "n_catalytic": n["catalytic"],
                "n_battery": n["battery"],
                "n_total": n["aging"] + n["catalytic"] + n["battery"],
                "is_pds": issn == PDS_ISSN,
                "scimago_sjr_2025": sci.get("scimago_sjr", ""),
                "scimago_cites_per_doc_2yr_2025": sci.get("scimago_cites_per_doc_2yr", ""),
                "scimago_sjr_best_quartile_2025": sci.get("scimago_sjr_best_quartile", ""),
                "scimago_h_index": sci.get("scimago_h_index", ""),
                "scimago_title": sci.get("scimago_title", ""),
                "scimago_sourceid": sci.get("scimago_sourceid", ""),
                "note": note,
            }
        )
    return rows


def coverage_block(papers: list[dict], key: str) -> dict:
    out = {}
    for f in [*FIELD_ORDER, "all"]:
        subset = papers if f == "all" else [p for p in papers if p["field"] == f]
        n = len(subset)
        n_ok = sum(1 for p in subset if p.get(key) is not None)
        out[f] = {"n_papers": n, "n_with_metric": n_ok, "coverage_pct": 100.0 * n_ok / n if n else 0.0}
    return out


def build_summary(papers: list[dict]) -> dict:
    oa = paper_values(papers, {}, "oa_2yr")
    sjr = paper_values(papers, {}, "sjr")
    cites = paper_values(papers, {}, "cites_doc_2yr")

    def pack(bucket, label_scope):
        block = {}
        for f in FIELD_ORDER:
            d = describe(bucket[f][label_scope])
            d["n_papers_in_scope"] = (
                sum(1 for p in papers if p["field"] == f and (label_scope == "all" or not p["is_pds"]))
            )
            d["coverage_pct"] = (
                100.0 * d["n"] / d["n_papers_in_scope"] if d["n_papers_in_scope"] else 0.0
            )
            block[f] = d
        return block

    def pairs(bucket, scope):
        out = {}
        for i, a in enumerate(FIELD_ORDER):
            for b in FIELD_ORDER[i + 1 :]:
                out[f"{a}|{b}"] = mw_u(bucket[a][scope], bucket[b][scope])
        return out

    return {
        "metric": {
            "name": "OpenAlex 2yr_mean_citedness",
            "window": WINDOW_LABEL,
            "definition": (
                "Citations received in 2025 by the source's works published in 2023 and 2024, "
                "divided by the number of those works. Unified window for every source; "
                "advances every 1 January. Denominator includes every work except peer reviews "
                "(unlike Clarivate JIF, which is restricted to articles and reviews)."
            ),
            "documentation": "https://help.openalex.org/data/common-attributes/",
            "clarivate_jif": "not obtained (no complete official public 2024/2025 JCR file)",
            "elsevier_citescore": "not obtained (no complete official public CiteScore file)",
            "secondary": (
                "SCImago Journal & Country Rank 2025: SJR and Citations/Doc. (2years). "
                "These are not Elsevier CiteScore and not Clarivate JIF."
            ),
        },
        "coverage_openalex_2yr": coverage_block(papers, "oa_2yr"),
        "coverage_scimago_sjr": coverage_block(papers, "sjr"),
        "coverage_scimago_cites_doc_2yr": coverage_block(papers, "cites_doc_2yr"),
        "openalex_2yr": {
            "all": pack(oa, "all"),
            "excluding_PDS": pack(oa, "excl_pds"),
            "mannwhitney_all": pairs(oa, "all"),
            "mannwhitney_excluding_PDS": pairs(oa, "excl_pds"),
        },
        "scimago_cites_per_doc_2yr_2025": {
            "all": pack(cites, "all"),
            "excluding_PDS": pack(cites, "excl_pds"),
            "mannwhitney_all": pairs(cites, "all"),
            "mannwhitney_excluding_PDS": pairs(cites, "excl_pds"),
        },
        "scimago_sjr_2025": {
            "all": pack(sjr, "all"),
            "excluding_PDS": pack(sjr, "excl_pds"),
        },
    }


def write_journal_csv(rows: list[dict]) -> None:
    """Per-journal values. OpenAlex columns go to journal_impact_by_journal.csv (tracked).
    SCImago columns go to journal_scimago_by_journal.csv, which stays local (.gitignore),
    because SCImago data are not redistributed."""
    fields = list(rows[0].keys())
    sci = [f for f in fields if f.startswith("scimago_")]
    keys = ["journal", "issn_l", "openalex_source_id"]
    for name, cols in (("journal_impact_by_journal.csv", [f for f in fields if f not in sci]),
                       ("journal_scimago_by_journal.csv", keys + sci)):
        path = OUT / name
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"Wrote {path}", flush=True)


def write_summary_csv(summary: dict) -> None:
    path = OUT / "journal_impact_summary.csv"
    fields = [
        "metric",
        "scope",
        "field",
        "n_papers_in_scope",
        "n_with_metric",
        "coverage_pct",
        "median",
        "q25",
        "q75",
        "iqr",
        "mean",
        "sd",
        "min",
        "max",
        "pct_ge_10",
        "pct_ge_15",
        "pct_lt_5",
        "pct_5_10",
        "pct_10_15",
        "mw_vs_aging_U",
        "mw_vs_aging_p",
        "mw_vs_catalytic_U",
        "mw_vs_catalytic_p",
        "mw_vs_battery_U",
        "mw_vs_battery_p",
    ]
    metric_map = [
        ("openalex_2yr_mean_citedness", summary["openalex_2yr"]),
        ("scimago_2025_cites_per_doc_2yr", summary["scimago_cites_per_doc_2yr_2025"]),
        ("scimago_2025_sjr", summary["scimago_sjr_2025"]),
    ]
    rows = []
    for metric_name, block in metric_map:
        for scope, scope_key, mw_key in (
            ("all", "all", "mannwhitney_all"),
            ("excluding_PDS", "excluding_PDS", "mannwhitney_excluding_PDS"),
        ):
            mw = block.get(mw_key) or {}
            for f in FIELD_ORDER:
                d = block[scope_key][f]
                rec = {
                    "metric": metric_name,
                    "scope": scope,
                    "field": f,
                    "n_papers_in_scope": d["n_papers_in_scope"],
                    "n_with_metric": d["n"],
                    "coverage_pct": f"{d['coverage_pct']:.4f}",
                    "median": _fmt(d["median"]),
                    "q25": _fmt(d["q25"]),
                    "q75": _fmt(d["q75"]),
                    "iqr": _fmt(d["iqr"]),
                    "mean": _fmt(d["mean"]),
                    "sd": _fmt(d["sd"]),
                    "min": _fmt(d["min"]),
                    "max": _fmt(d["max"]),
                    "pct_ge_10": _fmt(d["pct_ge_10"]),
                    "pct_ge_15": _fmt(d["pct_ge_15"]),
                    "pct_lt_5": _fmt((d.get("tier_pct") or {}).get("<5")),
                    "pct_5_10": _fmt((d.get("tier_pct") or {}).get("5–10")),
                    "pct_10_15": _fmt((d.get("tier_pct") or {}).get("10–15")),
                    "mw_vs_aging_U": "",
                    "mw_vs_aging_p": "",
                    "mw_vs_catalytic_U": "",
                    "mw_vs_catalytic_p": "",
                    "mw_vs_battery_U": "",
                    "mw_vs_battery_p": "",
                }
                for a, b in [("aging", "catalytic"), ("aging", "battery"), ("catalytic", "battery")]:
                    key = f"{a}|{b}"
                    if key not in mw:
                        continue
                    if f not in (a, b):
                        continue
                    other = b if f == a else a
                    rec[f"mw_vs_{other}_U"] = _fmt(mw[key]["U"], 4)
                    rec[f"mw_vs_{other}_p"] = _p(mw[key]["p"])
                rows.append(rec)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {path}", flush=True)


COMMUNITY_DISPLAY = {
    "aging": "Polymer aging",
    "catalytic": "Chemical recycling",
    "battery": "Battery aging",
}


def write_tier_shares_csv(summary: dict) -> None:
    """OpenAlex and SCImago cumulative shares in journals with 2yr citedness ≥10 and ≥15."""
    path = OUT / "journal_impact_tier_shares.csv"
    fields = [
        "metric",
        "scope",
        "field",
        "community",
        "n_with_metric",
        "n_ge_10",
        "n_ge_15",
        "pct_ge_10",
        "pct_ge_15",
        "pct_ge_10_1dp",
        "pct_ge_15_1dp",
    ]
    metric_map = [
        ("openalex_2yr_mean_citedness", summary["openalex_2yr"]),
        ("scimago_2025_cites_per_doc_2yr", summary["scimago_cites_per_doc_2yr_2025"]),
    ]
    rows = []
    for metric_name, block in metric_map:
        for scope, scope_key in (("all", "all"), ("excluding_PDS", "excluding_PDS")):
            for f in FIELD_ORDER:
                d = block[scope_key][f]
                rows.append({
                    "metric": metric_name,
                    "scope": scope,
                    "field": f,
                    "community": COMMUNITY_DISPLAY[f],
                    "n_with_metric": d["n"],
                    "n_ge_10": d.get("n_ge_10", ""),
                    "n_ge_15": d.get("n_ge_15", ""),
                    "pct_ge_10": _fmt(d["pct_ge_10"]),
                    "pct_ge_15": _fmt(d["pct_ge_15"]),
                    "pct_ge_10_1dp": f"{d['pct_ge_10']:.1f}",
                    "pct_ge_15_1dp": f"{d['pct_ge_15']:.1f}",
                })
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {path}", flush=True)



def _fmt(v, nd=4) -> str:
    if v is None:
        return ""
    return f"{float(v):.{nd}f}"


def _p(v) -> str:
    if v is None:
        return ""
    return f"{float(v):.6e}"


def update_summary_json(block: dict) -> None:
    path = OUT / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    summary["journal_impact"] = block
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {path}  [journal_impact]", flush=True)


# ---------------------------------------------------------------------------
# Figure 4
# ---------------------------------------------------------------------------

# Positions: Aging all/excl, Chemical recycling ("catalytic") all/excl, Battery (no PDS in sample)
POS = {
    "aging_all": 0.00,
    "aging_excl": 0.55,
    "catalytic_all": 1.50,
    "catalytic_excl": 2.05,
    "battery_all": 3.00,
}
GROUP_MID = {"aging": 0.275, "catalytic": 1.775, "battery": 3.00}


def _raincloud(ax, x, vals, color, rng, filled: bool = True, width: float = 0.36):
    if len(vals) == 0:
        return
    # Violin on the Tukey core only, so a single high-IF paper does not
    # stretch a long KDE spike and overstate the upper tail.
    q1, q3 = np.percentile(vals, [25, 75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    core = vals[(vals >= lo) & (vals <= hi)]
    if len(core) < 4:
        core = vals
    parts = ax.violinplot(
        [core],
        positions=[x],
        widths=width,
        showmeans=False,
        showmedians=False,
        showextrema=False,
    )
    for body in parts["bodies"]:
        body.set_facecolor(color)
        body.set_edgecolor(color)
        body.set_alpha(0.28 if filled else 0.16)
        body.set_linewidth(0.5)
    jitter = rng.uniform(-width * 0.18, width * 0.18, size=len(vals))
    ax.scatter(
        np.full(len(vals), x) + jitter,
        vals,
        s=5,
        color=color,
        alpha=0.28,
        linewidths=0,
        zorder=2,
        rasterized=True,
    )
    bp = ax.boxplot(
        [vals],
        positions=[x],
        widths=width * 0.32,
        showfliers=False,
        patch_artist=True,
        medianprops={"color": "#1a1a1a", "linewidth": 1.0},
        whiskerprops={"color": "#333333", "linewidth": 0.6},
        capprops={"color": "#333333", "linewidth": 0.6},
        boxprops={
            "facecolor": color if filled else "white",
            "edgecolor": color,
            "linewidth": 0.8,
            "alpha": 0.95,
        },
        zorder=3,
    )
    # median marker already in boxplot; add a white edge on unfilled boxes
    if not filled:
        for box in bp["boxes"]:
            box.set_hatch("///")
            box.set_alpha(1.0)

    # Distinct mean marker: short dashed segment + bold diamond, independent
    # of the solid median line already drawn by the boxplot.
    mean = float(np.mean(vals))
    hw = width * 0.22
    ax.plot(
        [x - hw, x + hw],
        [mean, mean],
        color="#111111",
        lw=1.45,
        ls=(0, (1.35, 0.70)),
        solid_capstyle="butt",
        zorder=5,
        clip_on=True,
    )
    ax.scatter(
        [x],
        [mean],
        marker="D",
        s=28,
        facecolor="#111111",
        edgecolor="white",
        linewidths=0.70,
        zorder=6,
        clip_on=True,
    )


def _bracket(ax, x1, x2, y, text, dh=0.7):
    ax.plot([x1, x1, x2, x2], [y - dh, y, y, y - dh], color="#333333", lw=0.6, clip_on=False)
    ax.text((x1 + x2) / 2.0, y + 0.15, text, ha="center", va="bottom", fontsize=6.5, color="#1a1a1a")


from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath

SERIF_REG = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Regular.ttf"
SERIF_BD = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Bold.ttf"
SERIF_SMBD = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Semibold.ttf"
SANS_BD = "/usr/share/fonts/truetype/sand-box/google/Lato/Lato-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/sand-box/google/Lato/Lato-Regular.ttf"
SANS_BLK = "/usr/share/fonts/truetype/sand-box/google/Fira Sans/FiraSans-ExtraBold.ttf"
SANS_COND = "/usr/share/fonts/truetype/sand-box/google/Fira Sans Extra Condensed/FiraSansExtraCondensed-Black.ttf"

ELSEVIER_ORANGE = "#FF6C00"
RSC_RED = "#C8102E"
RSC_NAVY = "#1B365D"
WILEY_RED = "#C43A2F"


def _register_cover_fonts() -> dict[str, FontProperties]:
    for fp in (SERIF_REG, SERIF_BD, SERIF_SMBD, SANS_BD, SANS_REG, SANS_BLK, SANS_COND):
        if Path(fp).exists():
            try:
                font_manager.fontManager.addfont(fp)
            except Exception:
                pass

    def fp(fname, weight="normal"):
        if Path(fname).exists():
            return FontProperties(fname=fname)
        return FontProperties(family="DejaVu Serif", weight=weight)

    cjk_reg = FontProperties(family="Noto Serif CJK SC")
    cjk_bd = FontProperties(family="Noto Serif CJK SC", weight="bold")
    return {
        "serif": fp(SERIF_REG),
        "serif_b": fp(SERIF_BD, "bold"),
        "serif_sb": fp(SERIF_SMBD, "semibold"),
        "cjk": cjk_reg,
        "cjk_b": cjk_bd,
        "sans": FontProperties(family="Noto Sans CJK SC"),
        "sans_b": FontProperties(family="Noto Sans CJK SC", weight="bold"),
        "mark": fp(SANS_BD, "bold"),
        "mark_reg": fp(SANS_REG),
        "mark_blk": fp(SANS_BLK, "bold"),
        "mark_cond": fp(SANS_COND, "bold"),
    }


def _star_path(cx: float, cy: float, r_out: float, r_in: float, n: int = 16) -> MplPath:
    verts = []
    for i in range(n * 2):
        ang = -np.pi / 2.0 + i * np.pi / n
        r = r_out if i % 2 == 0 else r_in
        verts.append((cx + r * np.cos(ang), cy + r * np.sin(ang)))
    verts.append(verts[0])
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(verts) - 2) + [MplPath.CLOSEPOLY]
    return MplPath(verts, codes)


def _data_len_to_pt(ax, length: float) -> float:
    """Convert a length in data coordinates to typographic points on *ax*."""
    p0 = ax.transData.transform((0.0, 0.0))
    p1 = ax.transData.transform((length, 0.0))
    pixels = float(np.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    return pixels * 72.0 / float(ax.figure.dpi)


def _text_wh_pt(ax, text: str, fontsize: float, fp) -> tuple[float, float]:
    """Rendered width and height of *text* in typographic points."""
    t = ax.text(0, 0, text, fontsize=fontsize, fontproperties=fp, alpha=0.0, zorder=0)
    ax.figure.canvas.draw()
    bb = t.get_window_extent(renderer=ax.figure.canvas.get_renderer())
    t.remove()
    return bb.width * 72.0 / ax.figure.dpi, bb.height * 72.0 / ax.figure.dpi


def _pt_to_data(ax) -> float:
    """Typographic points -> data units along the x-axis of *ax*."""
    ax_w_in = ax.get_position().width * ax.figure.get_size_inches()[0]
    xspan = abs(ax.get_xlim()[1] - ax.get_xlim()[0])
    return (xspan / ax_w_in) / 72.0 if ax_w_in else 0.0


def _fit_fontsize(ax, texts, fp, fs: float, max_w_pt: float, min_fs: float = 6.5) -> float:
    """Shrink *fs* until every string in *texts* is at most *max_w_pt* wide."""
    if isinstance(texts, str):
        texts = [texts]
    texts = [s for s in texts if s]
    if not texts or max_w_pt <= 0:
        return fs
    for _ in range(60):
        widest = max(_text_wh_pt(ax, s, fs, fp)[0] for s in texts)
        if widest <= max_w_pt or fs <= min_fs:
            return fs
        fs *= max(0.90, max_w_pt / widest)
    return fs


def _assert_texts_inside_circle(ax, cx, cy, r_data, artists, pad_frac: float = 0.08) -> None:
    """Raise if any text artist's bounding-box corner leaves the inner disc."""
    ax.figure.canvas.draw()
    renderer = ax.figure.canvas.get_renderer()
    c = ax.transData.transform((cx, cy))
    r_px = _data_len_to_pt(ax, r_data) * ax.figure.dpi / 72.0
    r_ok = r_px * (1.0 - pad_frac)
    for artist in artists:
        bb = artist.get_window_extent(renderer=renderer)
        for x, y in ((bb.x0, bb.y0), (bb.x0, bb.y1), (bb.x1, bb.y0), (bb.x1, bb.y1)):
            d = float(np.hypot(x - c[0], y - c[1]))
            if d > r_ok:
                raise RuntimeError(
                    f"Seal text {artist.get_text()!r} overflows the inner circle "
                    f"(corner distance {d:.1f}px > allowed {r_ok:.1f}px, "
                    f"inner radius {r_px:.1f}px, pad {pad_frac:.0%})"
                )


def _seal_stack_offsets(h1, h2, hs, f_lab, f_score):
    """Tight, vertically centred offsets (pt) for the 2-line label + numeral.

    Returns y-offsets of the three line centres relative to the disc centre,
    and the typographic gaps used. The stack is packed tightly so the two
    label lines read as one heading and the numeral sits just beneath,
    with no empty band in the middle of the disc.
    """
    # Gaps are modest fractions of the type size. Window-extent heights
    # already include some internal leading, so keep these small.
    # Window-extent heights already include internal leading, so keep the
    # two label lines packed and the numeral tucked just beneath.
    gap_lab = -0.04 * f_lab
    gap_num = 0.05 * f_score
    total = h1 + gap_lab + h2 + gap_num + hs
    y_top = 0.5 * total
    y1 = y_top - 0.5 * h1
    y2 = y1 - 0.5 * h1 - gap_lab - 0.5 * h2
    ys = y2 - 0.5 * h2 - gap_num - 0.5 * hs
    return y1, y2, ys, gap_lab, gap_num


def _seal_corners_fit(items, r_ok: float) -> bool:
    for w, h, y_off in items:
        for dx, dy in (
            (-0.5 * w, -0.5 * h),
            (-0.5 * w, 0.5 * h),
            (0.5 * w, -0.5 * h),
            (0.5 * w, 0.5 * h),
        ):
            if (dx ** 2 + (y_off + dy) ** 2) ** 0.5 > r_ok:
                return False
    return True


# Uniform seal typography, keyed by language and the disc radius in points
# (all nine seals on a figure share one key, so none shrink independently).
_SEAL_TYPE_CACHE: dict[tuple, tuple[float, float]] = {}


def _uniform_seal_fonts(ax, disc_r, english: bool, fonts: dict) -> tuple[float, float]:
    """One label size and one numeral size, fitted to the widest score '18.5'."""
    inner_r_pt = _data_len_to_pt(ax, disc_r)
    key = (english, round(inner_r_pt, 4))
    if key in _SEAL_TYPE_CACHE:
        return _SEAL_TYPE_CACHE[key]

    if english:
        line1, line2 = "2-YR", "CITEDNESS"
        fp1 = fonts["mark_cond"]
        fp2 = fonts["mark_cond"]
    else:
        line1, line2 = "两年", "篇均被引"
        fp1 = fonts["sans_b"]
        fp2 = fonts["sans_b"]
    fp_s = fonts["serif_b"]
    widest = "18.5"

    # Corner check uses an 8% radial safety margin inside the cream disc.
    r_ok = inner_r_pt * (1.0 - 0.08)

    # Lock the numeral at 50% of the disc diameter. That keeps the score at
    # about its previous absolute point size and leaves vertical room so
    # 2-YR CITEDNESS / 两年 篇均被引 can be set substantially larger.
    num_target = (2.0 * inner_r_pt) * 0.50
    w_ref, _ = _text_wh_pt(ax, widest, 10.0, fp_s)
    f_score = 10.0 * (num_target / w_ref) if w_ref else 10.0

    # Start the heading large (90% of the disc diameter) and shrink only
    # the label size until the centred stack fits. Never shrink per seal.
    label_target = (2.0 * inner_r_pt) * 0.90
    w_lab, _ = _text_wh_pt(ax, line2, 10.0, fp2)
    f_lab = 10.0 * (label_target / w_lab) if w_lab else 8.0

    def metrics(fl, fs):
        w1, h1 = _text_wh_pt(ax, line1, fl, fp1)
        w2, h2 = _text_wh_pt(ax, line2, fl, fp2)
        ws, hs = _text_wh_pt(ax, widest, fs, fp_s)
        y1, y2, ys, _, _ = _seal_stack_offsets(h1, h2, hs, fl, fs)
        items = ((w1, h1, y1), (w2, h2, y2), (ws, hs, ys))
        return items

    for _ in range(80):
        if _seal_corners_fit(metrics(f_lab, f_score), r_ok):
            break
        f_lab *= 0.97
    else:
        raise RuntimeError("Could not fit uniform seal typography inside the inner circle")

    _SEAL_TYPE_CACHE[key] = (f_lab, f_score)
    return f_lab, f_score


def _draw_seal(ax, cx, cy, r, value: float, english: bool, fonts: dict) -> None:
    """Starburst seal with typography locked across every journal in the figure.

    All nine seals share one font size for the 2-YR CITEDNESS heading (or the
    Chinese equivalent) and one font size for the numeral, fitted so the
    widest four-character value 18.5 sits inside the inner disc with
    comfortable horizontal padding. The two-line heading is sized as
    large as the disc allows; the numeral sits just beneath it. Sizes
    never shrink per seal.
    """
    outer = _star_path(cx, cy, r, r * 0.72, n=16)
    inner = _star_path(cx, cy, r * 0.93, r * 0.70, n=16)
    ring_r = r * 0.81
    disc_r = r * 0.77
    ax.add_patch(PathPatch(outer, facecolor="#5C3B12", edgecolor="#2A1A08", lw=0.7, zorder=8, joinstyle="miter", clip_on=False))
    ax.add_patch(PathPatch(inner, facecolor="#E8C56B", edgecolor="#8A5A14", lw=0.5, zorder=9, joinstyle="miter", clip_on=False))
    ax.add_patch(Circle((cx, cy), ring_r, facecolor="#F7EFD4", edgecolor="#8A5A14", lw=0.55, zorder=10, clip_on=False))
    ax.add_patch(Circle((cx, cy), disc_r, facecolor="#F7EFD4", edgecolor="#5C3B12", lw=0.55, zorder=10, clip_on=False))

    ax.figure.canvas.draw()
    if english:
        line1, line2 = "2-YR", "CITEDNESS"
        fp1 = fonts["mark_cond"]
        fp2 = fonts["mark_cond"]
    else:
        line1, line2 = "两年", "篇均被引"
        fp1 = fonts["sans_b"]
        fp2 = fonts["sans_b"]
    fp_s = fonts["serif_b"]
    score = f"{round(float(value), 1):.1f}"

    f_lab, f_score = _uniform_seal_fonts(ax, disc_r, english, fonts)

    inner_r_pt = _data_len_to_pt(ax, disc_r)
    pt_to_data = disc_r / inner_r_pt if inner_r_pt else 0.0

    w1, h1 = _text_wh_pt(ax, line1, f_lab, fp1)
    w2, h2 = _text_wh_pt(ax, line2, f_lab, fp2)
    # Place every numeral on the same baseline as the reference '18.5'
    # so 3- and 4-character scores line up across the row.
    _, hs_ref = _text_wh_pt(ax, "18.5", f_score, fp_s)
    ws, hs = _text_wh_pt(ax, score, f_score, fp_s)
    y1_off, y2_off, ys_off, _, _ = _seal_stack_offsets(h1, h2, hs_ref, f_lab, f_score)

    y1 = cy + y1_off * pt_to_data
    y2 = cy + y2_off * pt_to_data
    ys = cy + ys_off * pt_to_data

    t1 = ax.text(cx, y1, line1, ha="center", va="center", fontsize=f_lab,
                 fontproperties=fp1, color="#2A1A08", zorder=11, clip_on=False)
    t2 = ax.text(cx, y2, line2, ha="center", va="center", fontsize=f_lab,
                 fontproperties=fp2, color="#2A1A08", zorder=11, clip_on=False)
    t3 = ax.text(cx, ys, score, ha="center", va="center", fontsize=f_score,
                 fontproperties=fp_s, color="#1A1206", zorder=11, clip_on=False)
    _assert_texts_inside_circle(ax, cx, cy, disc_r, [t1, t2, t3], pad_frac=0.08)



def _xform_path(coords, cx, cy, s) -> MplPath:
    """Build a closed cubic/linear path from unit-space commands.

    Each item is ('M'|'L'|'C'|'Z', *xy). Coordinates are in a unit system
    where s scales and (cx, cy) is the origin.
    """
    verts = []
    codes = []
    for item in coords:
        op = item[0]
        if op == "M":
            x, y = item[1], item[2]
            verts.append((cx + s * x, cy + s * y))
            codes.append(MplPath.MOVETO)
        elif op == "L":
            x, y = item[1], item[2]
            verts.append((cx + s * x, cy + s * y))
            codes.append(MplPath.LINETO)
        elif op == "C":
            for k in range(3):
                x, y = item[1 + 2 * k], item[2 + 2 * k]
                verts.append((cx + s * x, cy + s * y))
                codes.append(MplPath.CURVE4)
        elif op == "Z":
            verts.append(verts[0])
            codes.append(MplPath.CLOSEPOLY)
    return MplPath(verts, codes)


def _elsevier_tree_path(cx, cy, r) -> MplPath:
    """Original stylized spreading-tree silhouette for the Elsevier mark.

    The canopy is the outer union of four overlapping discs (left, right,
    crown, and a small central filler), plus a flared trunk. This reads as
    a tree at small sizes rather than a lollipop. Original artwork, not a
    tracing of the official logo.
    """
    circles = (
        (-0.32, 0.22, 0.42),
        (0.32, 0.22, 0.42),
        (0.00, 0.52, 0.40),
        (0.00, 0.05, 0.22),
    )
    pts: list[tuple[float, float]] = []
    n_arc = 120
    for i, (ocx, ocy, orad) in enumerate(circles):
        for a in np.linspace(0.0, 2.0 * np.pi, n_arc, endpoint=False):
            x = ocx + orad * np.cos(a)
            y = ocy + orad * np.sin(a)
            if any((x - cx2) ** 2 + (y - cy2) ** 2 < r2 ** 2 - 1e-12
                   for j, (cx2, cy2, r2) in enumerate(circles) if j != i):
                continue
            pts.append((float(x), float(y)))
    mx = float(np.mean([p[0] for p in pts]))
    my = float(np.mean([p[1] for p in pts]))
    pts = sorted(pts, key=lambda p: np.arctan2(p[1] - my, p[0] - mx))

    def _closest(tx: float, ty: float) -> tuple[float, float]:
        return min(pts, key=lambda p: (p[0] - tx) ** 2 + (p[1] - ty) ** 2)

    left_join = _closest(-0.19, -0.06)
    right_join = _closest(0.19, -0.06)
    i_l = pts.index(left_join)
    rot = pts[i_l:] + pts[:i_l]
    i_r = rot.index(right_join)
    canopy = [rot[0]] + rot[:i_r:-1] + [rot[i_r]]
    trunk = [
        (0.12, left_join[1]),
        (0.135, -0.72),
        (-0.135, -0.72),
        (-0.12, left_join[1]),
    ]
    # Shift slightly down so the tree sits visually centred in the disc.
    y_shift = -0.08
    verts = [(cx + r * x, cy + r * (y + y_shift)) for x, y in (canopy + trunk + [canopy[0]])]
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(verts) - 2) + [MplPath.CLOSEPOLY]
    return MplPath(verts, codes)


def _mark_fs(scale: float, base_at_ref: float, ref: float = 0.16) -> float:
    """Publisher-mark type size, scaled with the mark geometry."""
    return base_at_ref * (scale / ref)


def _draw_elsevier_mark(ax, cx, cy, scale, fg, fonts, max_width=None) -> None:
    """Orange tree disc + ELSEVIER wordmark, centred on (cx, cy).

    The wordmark is left-aligned from a guaranteed gutter to the right of
    the disc, so the two never overlap. The assembled mark is fitted to
    *max_width* when given.
    """
    r = scale * 0.42
    gap = scale * 0.24
    fs = _mark_fs(scale, 7.6)
    ptd = _pt_to_data(ax)
    if max_width is not None and ptd:
        fs = _fit_fontsize(ax, "ELSEVIER", fonts["mark"], fs, (max_width - 2.0 * r - gap) / ptd, min_fs=6.0)
    text_w = _text_wh_pt(ax, "ELSEVIER", fs, fonts["mark"])[0] * ptd
    total = 2.0 * r + gap + text_w
    if max_width is not None and total > max_width and total > 0:
        shrink = max_width / total
        r *= shrink
        gap *= shrink
        text_w *= shrink
        fs *= shrink
        total = max_width
    left = cx - total / 2.0
    tree_cx = left + r
    text_x = tree_cx + r + gap
    ax.add_patch(Circle((tree_cx, cy), r, facecolor=ELSEVIER_ORANGE, edgecolor="none", zorder=6, clip_on=False))
    ax.add_patch(PathPatch(
        _elsevier_tree_path(tree_cx, cy + r * 0.04, r * 0.80),
        facecolor="#FFFFFF",
        edgecolor="none",
        zorder=7,
        clip_on=False,
    ))
    ax.text(
        text_x,
        cy - scale * 0.02,
        "ELSEVIER",
        ha="left",
        va="center",
        fontsize=fs,
        fontproperties=fonts["mark"],
        color=fg,
        zorder=7,
        clip_on=False,
    )


def _heater_shield_path(cx, cy, s) -> MplPath:
    cmds = [
        ("M", -0.46, 0.50),
        ("L", 0.46, 0.50),
        ("C", 0.46, 0.08, 0.22, -0.32, 0.00, -0.58),
        ("C", -0.22, -0.32, -0.46, 0.08, -0.46, 0.50),
        ("Z",),
    ]
    return _xform_path(cmds, cx, cy, s)


def _draw_rsc_mark(ax, cx, cy, scale, fg, fonts, max_width=None) -> None:
    """Heraldic shield + RSC wordmark + Royal Society of Chemistry line.

    All type sits in a column to the right of the crest, with a clear
    gutter, so the long name never runs under the shield.
    """
    s = scale * 0.52
    gap = scale * 0.22
    crest_half = s * 1.08 * 0.46
    ptd = _pt_to_data(ax)
    fs_rsc = _mark_fs(scale, 8.2)
    fs_sub = _mark_fs(scale, 7.3)
    sub_lines = ("ROYAL SOCIETY", "OF CHEMISTRY")
    if max_width is not None and ptd:
        text_budget_pt = (max_width - 2.0 * crest_half - gap) / ptd
        fs_rsc = _fit_fontsize(ax, "RSC", fonts["serif_b"], fs_rsc, text_budget_pt, min_fs=6.0)
        fs_sub = _fit_fontsize(ax, sub_lines, fonts["mark"], fs_sub, text_budget_pt, min_fs=4.8)
    w_rsc = _text_wh_pt(ax, "RSC", fs_rsc, fonts["serif_b"])[0] * ptd
    w_sub = max(_text_wh_pt(ax, s, fs_sub, fonts["mark"])[0] for s in sub_lines) * ptd
    text_w = max(w_rsc, w_sub)
    total = 2.0 * crest_half + gap + text_w
    if max_width is not None and total > max_width and total > 0:
        shrink = max_width / total
        s *= shrink
        gap *= shrink
        crest_half *= shrink
        fs_rsc *= shrink
        fs_sub *= shrink
        text_w *= shrink
        total = max_width
    left = cx - total / 2.0
    sh_cx = left + crest_half
    sh_cy = cy
    text_x = sh_cx + crest_half + gap

    ax.add_patch(PathPatch(
        _heater_shield_path(sh_cx, sh_cy, s * 1.08),
        facecolor="#E0C983",
        edgecolor="none",
        zorder=6,
        clip_on=False,
    ))
    ax.add_patch(PathPatch(
        _heater_shield_path(sh_cx, sh_cy, s),
        facecolor=RSC_RED,
        edgecolor="none",
        zorder=7,
        clip_on=False,
    ))
    # Three-point coronet sitting on the shield (inside the card frame).
    crown_y = sh_cy + s * 0.50
    band_w, band_h = s * 0.78, s * 0.09
    ax.add_patch(FancyBboxPatch(
        (sh_cx - band_w / 2.0, crown_y - band_h * 0.15),
        band_w,
        band_h,
        boxstyle="square,pad=0",
        facecolor="#E0C983",
        edgecolor="none",
        zorder=8,
        clip_on=False,
    ))
    for dx, hgt in ((-0.28, 0.26), (0.00, 0.36), (0.28, 0.26)):
        xs = [sh_cx + s * (dx - 0.10), sh_cx + s * dx, sh_cx + s * (dx + 0.10)]
        ys = [crown_y + band_h * 0.7, crown_y + s * hgt, crown_y + band_h * 0.7]
        ax.add_patch(Polygon(list(zip(xs, ys)), facecolor="#E0C983", edgecolor="none", zorder=8, clip_on=False))
    # Gold hexagon on the shield (chemical sciences cue).
    hex_r = s * 0.28
    angs = np.linspace(0, 2 * np.pi, 7) + np.pi / 6.0
    hx = sh_cx + hex_r * np.cos(angs)
    hy = sh_cy - s * 0.04 + hex_r * np.sin(angs)
    ax.plot(hx, hy, color="#E0C983", lw=0.8, zorder=8, solid_capstyle="round", clip_on=False)
    # Stack RSC above the two-line name with a clear vertical gutter.
    h_rsc = _text_wh_pt(ax, "RSC", fs_rsc, fonts["serif_b"])[1] * ptd
    h_sub = _text_wh_pt(ax, "ROYAL SOCIETY", fs_sub, fonts["mark"])[1] * ptd
    block = h_rsc + 0.035 + 2.0 * h_sub * 1.12
    y_rsc = cy + block / 2.0 - 0.5 * h_rsc
    y_sub = cy - block / 2.0 + h_sub * 1.12
    ax.text(
        text_x,
        y_rsc,
        "RSC",
        ha="left",
        va="center",
        fontsize=fs_rsc,
        fontproperties=fonts["serif_b"],
        color=fg,
        zorder=7,
        clip_on=False,
    )
    ax.text(
        text_x,
        y_sub,
        "ROYAL SOCIETY\nOF CHEMISTRY",
        ha="left",
        va="center",
        fontsize=fs_sub,
        fontproperties=fonts["mark"],
        color=fg,
        zorder=7,
        clip_on=False,
        linespacing=1.12,
    )


def _draw_wiley_mark(ax, cx, cy, scale, fg, fonts, max_width=None) -> None:
    """Bold WILEY-VCH masthead with a W monogram badge and a clear gutter."""
    b = scale * 0.78
    gap = scale * 0.24
    ptd = _pt_to_data(ax)
    fs_w = _mark_fs(scale, 11.6)
    fs_name = _mark_fs(scale, 9.2)
    if max_width is not None and ptd:
        fs_name = _fit_fontsize(ax, "WILEY-VCH", fonts["mark_cond"], fs_name, (max_width - b - gap) / ptd, min_fs=6.0)
    text_w = _text_wh_pt(ax, "WILEY-VCH", fs_name, fonts["mark_cond"])[0] * ptd
    total = b + gap + text_w
    if max_width is not None and total > max_width and total > 0:
        shrink = max_width / total
        b *= shrink
        gap *= shrink
        text_w *= shrink
        fs_w *= shrink
        fs_name *= shrink
        total = max_width
    left = cx - total / 2.0
    badge_cx = left + b / 2.0
    text_x = badge_cx + b / 2.0 + gap
    ax.add_patch(FancyBboxPatch(
        (badge_cx - b / 2.0, cy - b / 2.0),
        b,
        b,
        boxstyle="square,pad=0",
        facecolor=WILEY_RED,
        edgecolor="none",
        zorder=6,
        clip_on=False,
    ))
    ax.text(
        badge_cx,
        cy - scale * 0.015,
        "W",
        ha="center",
        va="center",
        fontsize=fs_w,
        fontproperties=fonts["mark_blk"],
        color="#FFFFFF",
        zorder=7,
        clip_on=False,
    )
    ax.text(
        text_x,
        cy + 0.18 * b,
        "WILEY-VCH",
        ha="left",
        va="center",
        fontsize=fs_name,
        fontproperties=fonts["mark_cond"],
        color=fg,
        zorder=7,
        clip_on=False,
    )
    # Rule under the wordmark, matching the measured word width.
    ax.plot(
        [text_x, text_x + text_w],
        [cy - 0.28 * b, cy - 0.28 * b],
        color=fg,
        lw=0.70,
        solid_capstyle="butt",
        zorder=7,
        clip_on=False,
    )


NAS_NAVY = "#0A2540"
NAS_GOLD = "#D4B16A"


def _draw_nas_mark(ax, cx, cy, scale, fg, fonts, max_width=None) -> None:
    """Original typographic NAS disc + NATIONAL ACADEMY OF SCIENCES masthead.

    A navy disc with a gold ring and an NAS monogram, plus a stacked
    wordmark in a reserved column to the right. This is original artwork,
    not a tracing of the official Academy seal or the PNAS logo.
    """
    r = scale * 0.52
    gap = scale * 0.22
    ptd = _pt_to_data(ax)
    fs_nas = _mark_fs(scale, 7.6)
    fs_name = _mark_fs(scale, 7.3)
    name_lines = ("NATIONAL ACADEMY", "OF SCIENCES")
    if max_width is not None and ptd:
        fs_name = _fit_fontsize(ax, name_lines, fonts["mark"], fs_name, (max_width - 2.0 * r - gap) / ptd, min_fs=4.8)
        # Keep the monogram inside the disc.
        fs_nas = _fit_fontsize(ax, "NAS", fonts["serif_b"], fs_nas, (2.0 * r * 0.70) / ptd, min_fs=4.5)
    text_w = max(_text_wh_pt(ax, s, fs_name, fonts["mark"])[0] for s in name_lines) * ptd
    total = 2.0 * r + gap + text_w
    if max_width is not None and total > max_width and total > 0:
        shrink = max_width / total
        r *= shrink
        gap *= shrink
        text_w *= shrink
        fs_nas *= shrink
        fs_name *= shrink
        total = max_width
    left = cx - total / 2.0
    disc_cx = left + r
    text_x = disc_cx + r + gap
    ax.add_patch(Circle((disc_cx, cy), r, facecolor=NAS_NAVY, edgecolor="none", zorder=6, clip_on=False))
    ax.add_patch(Circle(
        (disc_cx, cy),
        r * 0.84,
        facecolor=NAS_NAVY,
        edgecolor=NAS_GOLD,
        lw=0.65,
        zorder=7,
        clip_on=False,
    ))
    ax.text(
        disc_cx,
        cy - scale * 0.02,
        "NAS",
        ha="center",
        va="center",
        fontsize=fs_nas,
        fontproperties=fonts["serif_b"],
        color="#F4E6C3",
        zorder=8,
        clip_on=False,
    )
    ax.text(
        text_x,
        cy,
        "NATIONAL ACADEMY\nOF SCIENCES",
        ha="left",
        va="center",
        fontsize=fs_name,
        fontproperties=fonts["mark"],
        color=fg,
        zorder=7,
        clip_on=False,
        linespacing=1.12,
    )


def _draw_publisher_mark(ax, publisher: str, cx, cy, scale, fg, fonts, max_width=None) -> None:
    kw = dict(ax=ax, cx=cx, cy=cy, scale=scale, fg=fg, fonts=fonts, max_width=max_width)
    if publisher == "elsevier":
        _draw_elsevier_mark(**kw)
    elif publisher == "rsc":
        _draw_rsc_mark(**kw)
    elif publisher == "wiley":
        _draw_wiley_mark(**kw)
    elif publisher == "nas":
        _draw_nas_mark(**kw)
    else:
        raise ValueError(f"Unknown publisher mark: {publisher}")


# Stylized typographic "covers". Invented geometric layouts only: no real
# journal cover art is reproduced. Publisher identification marks (Elsevier,
# RSC, Wiley-VCH, National Academy of Sciences) are original vector drawings
# plus wordmarks, used solely to identify the publisher of each journal.
COVER_SPECS = [
    {
        "issn": "0141-3910",
        "value": 8.7,
        "abbrev": "PDS",
        "lines_en": ("POLYMER", "DEGRADATION", "AND STABILITY"),
        "lines_zh": ("聚合物降解", "与稳定性"),
        "kicker_en": "PDS",
        "kicker_zh": "PDS",
        "sub_en": "Polymer aging\n49.75th–84th\n(midpoint 66.9th)",
        "sub_zh": "聚合物老化\n第 49.75–84 百分位\n（中点 66.9）",
        "bg": "#2A4556",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "elsevier",
    },
    {
        "issn": "1463-9262",
        "value": 10.7,
        "abbrev": "Green Chem.",
        "lines_en": ("GREEN", "CHEMISTRY"),
        "lines_zh": ("绿色化学",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Chemical recycling\n66.9th percentile",
        "sub_zh": "化学回收\n第 66.9 百分位",
        "bg": "#1E3F34",
        "fg": "#F4F1EA",
        "accent": "#D9C48B",
        "publisher": "rsc",
    },
    {
        "issn": "1616-301X",
        "value": 18.5,
        "abbrev": "Adv. Funct. Mater.",
        "lines_en": ("ADVANCED", "FUNCTIONAL", "MATERIALS"),
        "lines_zh": ("先进功能材料",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Battery aging\n66.9th percentile",
        "sub_zh": "电池老化\n第 66.9 百分位",
        "bg": "#0E0E12",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "wiley",
    },
]


# Closest-to-mean representative journals (panel d). Same invented typographic
# cover style as panel c. Journal of Energy Chemistry is published by Elsevier
# B.V. and Science Press. The cover uses the Elsevier identification mark, as
# for the other Elsevier journal in this figure, and the joint imprint is
# stated in the caption.
MEAN_COVER_SPECS = [
    {
        "issn": "0165-2370",
        "value": 7.6,
        "abbrev": "J. Anal. Appl. Pyrolysis",
        "lines_en": ("JOURNAL OF", "ANALYTICAL", "AND APPLIED", "PYROLYSIS"),
        "lines_zh": ("分析与应用", "热解学报"),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Polymer aging\n(mean 7.7)",
        "sub_zh": "聚合物老化\n（均值 7.7）",
        "bg": "#3A2418",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "elsevier",
    },
    {
        "issn": "1463-9262",
        "value": 10.7,
        "abbrev": "Green Chem.",
        "lines_en": ("GREEN", "CHEMISTRY"),
        "lines_zh": ("绿色化学",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Chemical recycling\n(mean 11.1)",
        "sub_zh": "化学回收\n（均值 11.1）",
        "bg": "#1E3F34",
        "fg": "#F4F1EA",
        "accent": "#D9C48B",
        "publisher": "rsc",
    },
    {
        "issn": "2095-4956",
        "value": 16.6,
        "abbrev": "J. Energy Chem.",
        "lines_en": ("JOURNAL OF", "ENERGY", "CHEMISTRY"),
        "lines_zh": ("能源化学",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Battery aging\n(mean 15.7)",
        "sub_zh": "电池老化\n（均值 15.7）",
        "bg": "#1A2433",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "elsevier",
    },
]


# Exact community medians excluding PDS (Fig. 5, row c).
EXCL_PDS_COVER_SPECS = [
    {
        "issn": "0014-3057",
        "value": 6.9,
        "abbrev": "Eur. Polym. J.",
        "lines_en": ("EUROPEAN", "POLYMER", "JOURNAL"),
        "lines_zh": ("欧洲聚合物", "杂志"),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Polymer aging\n(excl. PDS, 6.9)",
        "sub_zh": "聚合物老化\n（除 PDS，6.9）",
        "bg": "#1F3A3A",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "elsevier",
    },
    {
        "issn": "0027-8424",
        "value": 10.6,
        "abbrev": "PNAS",
        "lines_en": ("PNAS",),
        "lines_zh": ("美国科学院院报",),
        "kicker_en": "PROCEEDINGS OF THE\nNATIONAL ACADEMY\nOF SCIENCES",
        "kicker_zh": "PNAS",
        "sub_en": "Chemical recycling\n(excl. PDS, 10.6)",
        "sub_zh": "化学回收\n（除 PDS，10.6）",
        "bg": "#0C1C33",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "nas",
    },
    {
        "issn": "1433-7851",
        "value": 16.6,
        "abbrev": "Angew. Chem. Int. Ed.",
        "lines_en": ("ANGEWANDTE", "CHEMIE", "INTERNATIONAL", "EDITION"),
        "lines_zh": ("应用化学", "国际版"),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Battery aging\n(median 16.6)",
        "sub_zh": "电池老化\n（中位数 16.6）",
        "bg": "#1A1010",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "publisher": "wiley",
    },
]


def _draw_cover(ax, x0, y0, w, h, spec, english: bool, fonts: dict) -> None:
    bg, fg, accent = spec["bg"], spec["fg"], spec["accent"]
    ax.add_patch(
        FancyBboxPatch(
            (x0, y0),
            w,
            h,
            boxstyle="square,pad=0",
            facecolor=bg,
            edgecolor="#0A0A0A",
            linewidth=0.7,
            zorder=2,
        )
    )
    inset = 0.026
    ax.add_patch(
        FancyBboxPatch(
            (x0 + inset, y0 + inset),
            w - 2 * inset,
            h - 2 * inset,
            boxstyle="square,pad=0",
            facecolor="none",
            edgecolor=accent,
            linewidth=0.5,
            zorder=3,
        )
    )

    # Publisher identification mark in a reserved top band, well clear of
    # the gold frame, the journal title, and the starburst seal (the seal
    # sits entirely outside the card).
    mark_cx = x0 + w / 2.0
    mark_cy = y0 + h * 0.835
    # Convert typographic points to data units so title leading stays
    # proportional when the card is enlarged.
    pt_to_data = _pt_to_data(ax)
    # Generous gutter between the gold frame and every line of type, so
    # titles never kiss the inner border. Publisher marks are scaled to
    # stay clearly subordinate to the journal title.
    inner_gutter = 0.048 * w
    inner_w = (w - 2.0 * inset) - 2.0 * inner_gutter
    max_w_pt = inner_w / pt_to_data if pt_to_data else 0.0
    mark_scale = 0.138 * (w / 1.00)
    _draw_publisher_mark(
        ax, spec["publisher"], mark_cx, mark_cy,
        scale=mark_scale, fg=fg, fonts=fonts, max_width=inner_w,
    )

    lines = spec["lines_en"] if english else spec["lines_zh"]
    n_lines = len(lines)
    title_fp = fonts["serif_b"] if english else fonts["cjk_b"]
    # Absolute point sizes chosen so journal titles read at about 12-16 pt
    # when the figure is placed 15.8 cm wide on an A4 page.
    if n_lines == 1 and len(lines[0]) <= 8:
        title_size = 20.0 if english else 16.0
    elif n_lines == 1:
        title_size = 15.0 if english else 13.5
    elif n_lines >= 4:
        title_size = 14.0 if english else 13.2
    else:
        title_size = 14.6 if english else 13.8

    kicker = spec["kicker_en"] if english else spec["kicker_zh"]
    n_k = (kicker.count("\n") + 1) if kicker else 0
    if kicker:
        if n_k >= 3:
            kicker_size = 8.6
        elif n_k == 1:
            kicker_size = 10.4
        else:
            kicker_size = 9.0
        kicker_size = _fit_fontsize(
            ax, kicker.split("\n"), fonts["serif_sb"], kicker_size, max_w_pt, min_fs=6.5,
        )
    else:
        kicker_size = 0.0

    title_size = _fit_fontsize(ax, lines, title_fp, title_size, max_w_pt, min_fs=8.0)

    # Vertical bands: mark (top), title (middle), optional kicker (bottom),
    # each separated by a clear gutter in data units.
    mark_half = mark_scale * 0.62
    y_mark_bot = mark_cy - mark_half
    kicker_block_h = (kicker_size * (1.12 * max(n_k, 1) + 0.15) * pt_to_data) if kicker else 0.0
    y_kicker = y0 + h * 0.125 + 0.5 * kicker_block_h
    y_title_top = y_mark_bot - 0.045 * h
    y_title_bot = (y_kicker + 0.5 * kicker_block_h + 0.050 * h) if kicker else (y0 + 0.10 * h)
    title_mid = 0.5 * (y_title_top + y_title_bot)
    # Shrink the title only if the stacked lines would collide with the
    # publisher mark or the kicker.
    leading = 1.08 if n_lines >= 4 else 1.14
    for _ in range(24):
        block_h = title_size * leading * n_lines * pt_to_data
        if block_h <= max(0.01, y_title_top - y_title_bot):
            break
        title_size *= 0.96
    else:
        block_h = title_size * leading * n_lines * pt_to_data
    step = title_size * leading * pt_to_data

    if n_lines == 1:
        ax.text(
            x0 + w / 2.0,
            title_mid,
            lines[0],
            ha="center",
            va="center",
            color=fg,
            fontsize=title_size,
            fontproperties=title_fp,
            zorder=6,
            clip_on=False,
        )
    else:
        span = step * (n_lines - 1)
        top = title_mid + span / 2.0
        for i, line in enumerate(lines):
            ax.text(
                x0 + w / 2.0,
                top - i * step,
                line,
                ha="center",
                va="center",
                color=fg,
                fontsize=title_size,
                fontproperties=title_fp,
                zorder=6,
                clip_on=False,
            )

    if kicker:
        ax.text(
            x0 + w / 2.0,
            y_kicker,
            kicker,
            ha="center",
            va="center",
            color=accent,
            fontsize=kicker_size,
            fontproperties=fonts["serif_sb"],
            zorder=6,
            linespacing=1.12,
            clip_on=False,
        )


def _pds_percentile_equivalence(papers: list[dict]) -> dict:
    """Empirical percentile range of PDS (8.71) in aging, and same-percentile journals.

    The tied PDS block occupies [100 * n_< / n, 100 * n_<= / n]. The midpoint
    percentile is 100 * (n_< + 0.5 n_=) / n. Equivalents in the other samples
    are the unique journal at that percentile (NumPy linear / Hyndman–Fan type 7).
    """
    def vals(field):
        return np.array([p["oa_2yr"] for p in papers if p["field"] == field and p.get("oa_2yr") is not None], dtype=float)

    aging = vals("aging")
    n = int(aging.size)
    n_lt = int(np.sum(aging < 8.71))
    n_eq = int(np.sum(np.isclose(aging, 8.71)))
    n_le = n_lt + n_eq
    p_lt = 100.0 * n_lt / n
    p_le = 100.0 * n_le / n
    p_mid = 100.0 * (n_lt + 0.5 * n_eq) / n
    out = {
        "n_aging": n,
        "n_lt": n_lt,
        "n_eq": n_eq,
        "n_le": n_le,
        "n_gt": n - n_le,
        "p_lt": p_lt,
        "p_le": p_le,
        "p_mid": p_mid,
        "equivalents": {},
    }
    for field in FIELD_ORDER:
        items = [
            (p["oa_2yr"], p["journal"], p.get("issn_l") or "")
            for p in papers
            if p["field"] == field and p.get("oa_2yr") is not None
        ]
        v = np.array([x[0] for x in items], dtype=float)
        y = float(np.percentile(v, p_mid))
        at = [it for it in items if abs(it[0] - y) < 1e-9]
        journals: dict[str, dict] = {}
        for val, name, issn in at:
            rec = journals.setdefault(issn, {"journal": name, "issn_l": issn, "oa_2yr": val, "n_papers": 0})
            rec["n_papers"] += 1
        # unique primary journal at this value (largest n, then name)
        primary = sorted(journals.values(), key=lambda r: (-r["n_papers"], r["journal"]))[0]
        out["equivalents"][field] = {**primary, "n_at_value": sum(r["n_papers"] for r in journals.values())}
    return out


def _draw_cover_panel(
    ax,
    fig,
    english: bool,
    specs: list[dict],
    letter: str,
    title: str,
    *,
    sub_bold: bool = False,
) -> None:
    """One row of stylized typographic covers + right-side starburst seals.

    Each card has a reserved publisher-mark band, a gold inner frame and a
    dedicated seal column with a generous gutter. Nothing overlaps the seal,
    the title or the mark. Lettering on every seal is fitted inside the
    inner circle (see `_draw_seal`).
    """
    fonts = _register_cover_fonts()
    ax.set_axis_off()
    # Draw once so data-to-point conversions in `_draw_seal` are valid.
    fig.canvas.draw()
    bbox = ax.get_position()
    fig_w, fig_h = fig.get_size_inches()
    ax_w, ax_h = bbox.width * fig_w, bbox.height * fig_h

    n = len(specs)
    # Larger seals so 2-YR CITEDNESS and the 1-decimal score stay legible
    # at ~16 cm width, with a generous gutter to the card and the next unit.
    card_w = 1.08
    seal_r = 0.38
    seal_gap = 0.11  # card right edge -> outermost star tip
    unit_w = card_w + seal_gap + 2.0 * seal_r
    header_h = 0.30
    sub_space = 0.40
    side = 0.14
    inter_min = 0.11
    xspan = n * unit_w + 2.0 * side + (n - 1) * inter_min
    yspan = xspan * ax_h / ax_w
    ax.set_xlim(0, xspan)
    ax.set_ylim(0, yspan)
    ax.set_aspect("equal", adjustable="box")

    y0 = sub_space
    max_h = (yspan - header_h) - y0
    # Prefer a tall portrait card so multi-line titles can be set large.
    card_h = min(1.62, max(1.15, max_h))
    if card_h > max_h:
        card_h = max(1.05, max_h)

    remaining = xspan - n * unit_w
    inter = (remaining - 2.0 * side) / (n - 1) if n > 1 else 0.0
    if inter + 1e-9 < inter_min:
        raise RuntimeError(f"Cover-row gutter too tight: inter={inter:.3f} < {inter_min:.3f}")

    ax.text(
        0.0,
        yspan - 0.015,
        rf"$\mathbf{{{letter}}}$  " + title,
        ha="left",
        va="top",
        fontsize=13.0,
        fontproperties=fonts["sans_b"],
        color="#1a1a1a",
        zorder=7,
        clip_on=False,
    )

    for i, spec in enumerate(specs):
        x0 = side + i * (unit_w + inter)
        _draw_cover(ax, x0, y0, card_w, card_h, spec, english, fonts)
        cx = x0 + card_w + seal_gap + seal_r
        cy = y0 + card_h / 2.0
        _draw_seal(ax, cx, cy, seal_r, spec["value"], english, fonts)
        sub = spec["sub_en"] if english else spec["sub_zh"]
        # One size and one weight for all nine captions across rows a–c.
        # Long labels are wrapped in the cover specs, never shrunk per cell.
        sub_fp = fonts["sans"]
        sub_fs = 10.4
        sub_cx = x0 + card_w / 2.0
        ptd = _pt_to_data(ax)
        max_half = card_w / 2.0 + seal_gap - 0.008
        max_w_pt = (2.0 * max_half) / ptd if ptd else 0.0
        if max_w_pt:
            widest = max(_text_wh_pt(ax, line, sub_fs, sub_fp)[0] for line in sub.split("\n") if line)
            if widest > max_w_pt + 0.15:
                raise RuntimeError(
                    f"Caption {sub!r} overflows at uniform {sub_fs} pt "
                    f"({widest:.1f} pt > {max_w_pt:.1f} pt)"
                )
        ax.text(
            sub_cx,
            y0 - 0.065,
            sub,
            ha="center",
            va="top",
            fontsize=sub_fs,
            fontproperties=sub_fp,
            color="#1a1a1a",
            zorder=6,
            linespacing=1.18,
            clip_on=False,
        )


def _median_callout(ax, x, y, text, ha="left", va="center", dx=0.0, dy=0.0):
    ax.text(
        x + dx,
        y + dy,
        text,
        ha=ha,
        va=va,
        fontsize=7.0,
        color="#1a1a1a",
        bbox=dict(facecolor="white", edgecolor="none", pad=0.60, alpha=0.90),
        zorder=5,
        clip_on=False,
    )


def plot_impact(papers: list[dict], summary: dict, out_path: Path, english: bool = True) -> None:
    """Fig. 4: two-panel statistical figure (broken-axis distribution + impact tiers)."""
    setup_style()
    oa = paper_values(papers, {}, "oa_2yr")
    if english:
        t_a = "Journal 2-year impact"
        t_b = "Share by impact tier"
        legend_median, legend_mean = "Median", "Mean"
        ylab_a = "OpenAlex 2-year mean citedness"
        ylab_b = "% of papers"
        field_labs = community_label_map(True)
        all_lab, excl_lab = "all", "excl."
        tier_labs = ["<5", "5–10", "10–15", "≥15"]
        legend_all, legend_excl = "all papers", "excl. PDS"
        pds_lab, t15_lab = "PDS (8.7)", "tier ≥15"
        epj_lab, pnas_lab, angew_lab = "Eur. Polym. J. (6.9)", "PNAS (10.6)", "Angew. (16.6)"
    else:
        t_a = "期刊两年影响"
        t_b = "影响分层占比"
        legend_median, legend_mean = "中位数", "均值"
        ylab_a = "OpenAlex 两年篇均被引"
        ylab_b = "论文占比 %"
        field_labs = community_label_map(False)
        all_lab, excl_lab = "全部", "除 PDS"
        tier_labs = ["<5", "5–10", "10–15", "≥15"]
        legend_all, legend_excl = "全部论文", "除 PDS"
        pds_lab, t15_lab = "PDS (8.7)", "≥15 档"
        epj_lab, pnas_lab, angew_lab = "Eur. Polym. J. (6.9)", "PNAS (10.6)", "Angew. (16.6)"

    fig = plt.figure(figsize=(7.2, 4.05), dpi=600)
    fig.patch.set_facecolor("white")

    # Generous two-panel layout now that journal-cover rows live in Fig. 5.
    # Panel a is a broken y-axis (ax_bot + ax_top); panel b is one full-height
    # axis. Both panels share the same figure y0 and the same top (y0 + h) so
    # the x-axis baselines and the title baseline can be locked together.
    # Slightly shorter axes than before so two cumulative-share label
    # rows can sit above panel b without colliding with the shared titles.
    # Titles stay at a fixed figure-y so panels a and b remain dead-level.
    y0, h = 0.175, 0.645
    title_y = 0.965
    gap = 0.018
    h_top = 0.145
    h_bot = h - h_top - gap
    left_a, width_a = 0.086, 0.515
    # Wider panel b than the old 0.215, so "Chemical" / "Battery" group
    # labels have a visible gutter between them.
    left_b, width_b = 0.648, 0.260
    ax_bot = fig.add_axes([left_a, y0, width_a, h_bot])
    ax_top = fig.add_axes([left_a, y0 + h_bot + gap, width_a, h_top], sharex=ax_bot)
    ax_b = fig.add_axes([left_b, y0, width_b, h])

    series = [
        ("aging", "all", POS["aging_all"], True),
        ("aging", "excl_pds", POS["aging_excl"], False),
        ("catalytic", "all", POS["catalytic_all"], True),
        ("catalytic", "excl_pds", POS["catalytic_excl"], False),
        ("battery", "all", POS["battery_all"], True),
    ]
    for ax in (ax_bot, ax_top):
        rng_i = np.random.default_rng(42)
        for field, scope, x, filled in series:
            _raincloud(ax, x, oa[field][scope], FIELD_COLORS[field], rng_i, filled=filled)
        ax.set_xlim(-0.40, 3.40)
        ax.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        thin_spines(ax)

    ax_bot.set_ylim(0, 32)
    ax_bot.set_yticks([0, 5, 10, 15, 20, 25, 30])
    ax_top.set_ylim(36, 72)
    ax_top.set_yticks([40, 60])
    ax_top.spines["bottom"].set_visible(False)
    ax_top.tick_params(axis="x", bottom=False, labelbottom=False)

    d_brk = 0.012
    brk_kw = dict(transform=ax_top.transAxes, color="#444444", clip_on=False, lw=0.7)
    ax_top.plot((-d_brk, +d_brk), (-0.06, +0.06), **brk_kw)
    brk_kw.update(transform=ax_bot.transAxes)
    ax_bot.plot((-d_brk, +d_brk), (1 - 0.018, 1 + 0.018), **brk_kw)

    # Reference lines distinguished by line style, not colour alone.
    # Horizontal positions use the exact (unrounded) journal values.
    ax_bot.axhline(8.71, color="#555555", lw=0.7, ls="--", zorder=1.5)
    ax_bot.axhline(15.0, color="#333333", lw=0.7, ls=":", alpha=0.95, zorder=1.5)
    ax_bot.text(-0.36, 15.0 + 0.35, t15_lab, ha="left", va="bottom", fontsize=7.0, color="#333333")

    _median_callout(ax_bot, 1.02, 8.71, pds_lab, ha="center", va="bottom", dy=0.42)
    _median_callout(ax_bot, 1.02, 6.89, epj_lab, ha="center", va="top", dy=-0.42)
    _median_callout(ax_bot, 2.48, 10.61, pnas_lab, ha="center", va="top", dy=-0.50)
    _median_callout(ax_bot, 2.55, 16.64, angew_lab, ha="left", va="bottom", dy=0.55)

    mw = summary["openalex_2yr"]["mannwhitney_all"]
    _bracket(ax_top, POS["aging_all"], POS["catalytic_all"], 61.5, stars(mw["aging|catalytic"]["p"]), dh=2.2)
    _bracket(ax_top, POS["catalytic_all"], POS["battery_all"], 61.5, stars(mw["catalytic|battery"]["p"]), dh=2.2)
    _bracket(ax_top, POS["aging_all"], POS["battery_all"], 68.5, stars(mw["aging|battery"]["p"]), dh=2.2)

    ax_bot.set_xticks(
        [POS["aging_all"], POS["aging_excl"], POS["catalytic_all"], POS["catalytic_excl"], POS["battery_all"]]
    )
    ax_bot.set_xticklabels([all_lab, excl_lab, all_lab, excl_lab, all_lab], fontsize=7.6)
    ax_bot.tick_params(axis="x", length=0, pad=2)
    ax_bot.tick_params(axis="y", labelsize=7.6)
    ax_top.tick_params(axis="y", labelsize=7.6)
    def _fig_x(ax, xdata: float) -> float:
        x0, x1 = ax.get_xlim()
        pos = ax.get_position()
        return pos.x0 + (xdata - x0) / (x1 - x0) * pos.width

    # Same figure-y for two-line group names under both panels (below tick labels).
    group_label_y = y0 - 0.055
    group_kw = dict(ha="center", va="top", fontsize=8.0, color="#1a1a1a", linespacing=0.95)
    for field, xmid in GROUP_MID.items():
        fig.text(_fig_x(ax_bot, xmid), group_label_y, field_labs[field], **group_kw)
    fig.text(0.018, y0 + h / 2.0, ylab_a, va="center", rotation="vertical", fontsize=9)
    handles = [
        Patch(facecolor="#666666", edgecolor="#666666", label=legend_all, alpha=0.9),
        Patch(facecolor="white", edgecolor="#666666", hatch="///", label=legend_excl),
        Line2D([0], [0], color="#111111", lw=1.5, solid_capstyle="butt", label=legend_median),
        Line2D(
            [0],
            [0],
            color="#111111",
            lw=1.5,
            ls=(0, (1.35, 0.70)),
            marker="D",
            markersize=5.0,
            markerfacecolor="#111111",
            markeredgecolor="white",
            markeredgewidth=0.55,
            label=legend_mean,
        ),
    ]
    ax_bot.legend(
        handles=handles,
        loc="upper left",
        fontsize=7.2,
        frameon=False,
        handlelength=1.55,
        borderpad=0.15,
        labelspacing=0.30,
        handletextpad=0.45,
    )
    # Titles are placed in figure coordinates at one shared y, not in
    # axes coordinates. y=1.22 on the short broken-axis ax_top is far
    # below the same axes-fraction on the full-height ax_b.
    # Titles share one fixed figure-y (set above with the axes), leaving
    # room for two cumulative-share label rows above panel b.
    title_kw = dict(ha="left", va="bottom", fontsize=9, fontweight="bold",
                    color="#1a1a1a")
    fig.text(left_a - 0.048, title_y, f"a  {t_a}", **title_kw)

    tier_colors = {
        "<5": "#D9D9D9",
        "5–10": OKABE["sky"],
        "10–15": OKABE["orange"],
        "≥15": OKABE["vermillion"],
    }
    # Panel-b x positions: slightly wider within-pair spacing than panel a
    # so the five ≥15% labels can share one baseline without touching.
    pos_b = {
        "aging_all": 0.00,
        "aging_excl": 0.66,
        "catalytic_all": 1.40,
        "catalytic_excl": 2.18,
        "battery_all": 3.00,
    }
    group_mid_b = {
        "aging": 0.33,
        "catalytic": 1.79,
        "battery": 3.00,
    }
    bar_specs = [
        ("aging", "all", pos_b["aging_all"]),
        ("aging", "excl_pds", pos_b["aging_excl"]),
        ("catalytic", "all", pos_b["catalytic_all"]),
        ("catalytic", "excl_pds", pos_b["catalytic_excl"]),
        ("battery", "all", pos_b["battery_all"]),
    ]
    width = 0.36
    # Two stacked label rows above every bar, each on its own baseline:
    # lower row = ≥15 (the top segment), upper row = ≥10 (cumulative).
    pct_y_15 = 103.2
    pct_y_10 = 111.0
    ge10_labs = "≥10" if english else "≥10"
    ge15_labs = "≥15" if english else "≥15"
    for field, scope, x in bar_specs:
        d = describe(oa[field][scope])
        bottom = 0.0
        for lab, *_ in TIERS:
            hgt = d["tier_pct"][lab]
            ax_b.bar(
                x,
                hgt,
                width=width,
                bottom=bottom,
                color=tier_colors[lab],
                edgecolor="white",
                linewidth=0.4,
                zorder=2,
            )
            bottom += hgt
        ax_b.text(
            x, pct_y_15, f"{d['pct_ge_15']:.1f}%",
            ha="center", va="bottom", fontsize=6.4,
            color="#1a1a1a", fontweight="bold",
            clip_on=False, zorder=3,
        )
        ax_b.text(
            x, pct_y_10, f"{d['pct_ge_10']:.1f}%",
            ha="center", va="bottom", fontsize=6.4,
            color="#1a1a1a", fontweight="bold",
            clip_on=False, zorder=3,
        )

    ax_b.set_xticks(
        [pos_b["aging_all"], pos_b["aging_excl"], pos_b["catalytic_all"], pos_b["catalytic_excl"], pos_b["battery_all"]]
    )
    ax_b.set_xticklabels([all_lab, excl_lab, all_lab, excl_lab, all_lab], fontsize=7.6)
    ax_b.tick_params(axis="x", length=0, pad=2)
    ax_b.tick_params(axis="y", labelsize=7.6)
    # Slightly tighter data xlim than panel a so the three group labels
    # spread across the already-wider panel and do not nearly touch.
    ax_b.set_xlim(-0.22, 3.22)
    # Nudge the outer group names a little farther apart than the bar
    # midpoints, which is enough breathing room in this narrow panel.
    group_x_b = {"aging": group_mid_b["aging"] - 0.04,
                 "catalytic": group_mid_b["catalytic"] - 0.08,
                 "battery": group_mid_b["battery"] + 0.10}
    for field, xmid in group_x_b.items():
        fig.text(_fig_x(ax_b, xmid), group_label_y, field_labs[field], **group_kw)
    ax_b.set_ylabel(ylab_b, fontsize=9)
    ax_b.set_ylim(0, 100)
    def _fig_y(ax, ydata: float) -> float:
        y0_, y1_ = ax.get_ylim()
        pos = ax.get_position()
        return pos.y0 + (ydata - y0_) / (y1_ - y0_) * pos.height
    key_kw = dict(ha="right", va="bottom", fontsize=6.2, fontweight="bold",
                  color="#1a1a1a")
    # Row keys sit in the left margin, on the same baselines as the percentages.
    # ylim must already be (0, 100), or these figure-y values land on the axis.
    fig.text(_fig_x(ax_b, -0.42), _fig_y(ax_b, pct_y_10), ge10_labs, **key_kw)
    fig.text(_fig_x(ax_b, -0.42), _fig_y(ax_b, pct_y_15), ge15_labs, **key_kw)
    ax_b.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0)
    ax_b.set_axisbelow(True)
    thin_spines(ax_b)
    ax_b.legend(
        handles=[Patch(facecolor=tier_colors[lab], edgecolor="none", label=lab) for lab in tier_labs],
        loc="upper left",
        fontsize=7.4,
        frameon=False,
        handlelength=1.0,
        bbox_to_anchor=(1.02, 1.0),
        borderpad=0.2,
        labelspacing=0.35,
    )
    fig.text(left_b - 0.048, title_y, f"b  {t_b}", **title_kw)

    fig.savefig(out_path, dpi=600, facecolor="white")
    fig.savefig(out_path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out_path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print(f"Wrote chart: {out_path}", flush=True)


def plot_journal_anchors(out_path: Path, english: bool = True) -> None:
    """Fig. 5: three-row stylized journal-cover showcase at evaluative anchors."""
    setup_style()
    if english:
        t_a = "Same within-field percentile (66.875th, mid-rank of PDS in polymer aging)"
        t_b = "Closest multi-paper journal to each community mean"
        t_c = "Exact community medians excluding PDS"
    else:
        t_a = "与聚合物老化样本中 PDS 相同百分位的期刊（第 66.875 百分位）"
        t_b = "最接近各共同体均值、且样本内不止一篇的期刊"
        t_c = "剔除 PDS 后的精确共同体中位数期刊"

    # Fixed canvas (no tight crop) so the PNG is a true 600 dpi raster of the
    # stated figure size, and typography can be targeted to a 15.8 cm page width.
    fig = plt.figure(figsize=(7.0, 7.95), dpi=600)
    fig.patch.set_facecolor("white")
    left, width = 0.028, 0.944
    bottom0, top_margin, gap = 0.018, 0.014, 0.026
    total_h = 1.0 - bottom0 - top_margin - 2.0 * gap
    row_h = total_h / 3.0
    ax_c = fig.add_axes([left, bottom0, width, row_h])
    ax_b = fig.add_axes([left, bottom0 + row_h + gap, width, row_h])
    ax_a = fig.add_axes([left, bottom0 + 2.0 * (row_h + gap), width, row_h])

    _draw_cover_panel(ax_a, fig, english, COVER_SPECS, "a", t_a, sub_bold=False)
    _draw_cover_panel(ax_b, fig, english, MEAN_COVER_SPECS, "b", t_b, sub_bold=True)
    _draw_cover_panel(ax_c, fig, english, EXCL_PDS_COVER_SPECS, "c", t_c, sub_bold=True)

    # rcParams sets savefig.bbox="tight"; passing bbox_inches=None would
    # inherit that and crop the canvas. Force a full-figure 600 dpi raster.
    with plt.rc_context({"savefig.bbox": None, "savefig.pad_inches": 0.0}):
        fig.savefig(out_path, dpi=600, facecolor="white")
        fig.savefig(out_path.with_suffix(".pdf"), facecolor="white",
                    metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(out_path.with_suffix(".svg"), facecolor="white",
                    metadata={"Date": None})
    plt.close(fig)
    print(f"Wrote chart: {out_path}", flush=True)


# ---------------------------------------------------------------------------
# Robustness: non-independence of papers that share one journal-level value
# ---------------------------------------------------------------------------
ROBUST_SEED = 42
ROBUST_B = 10_000
ROBUST_METRICS = (
    ("oa_2yr", "openalex_2yr_mean_citedness"),
    ("cites_doc_2yr", "scimago_2025_cites_per_doc_2yr"),
)
ROBUST_SCOPES = (("all", "all"), ("excl_pds", "excluding_PDS"))


def journal_clusters(papers: list[dict], key: str, field: str, scope: str):
    """Unique journals in a field (journal value, paper count). Papers without a value are dropped."""
    vals: dict[str, float] = {}
    cnt: dict[str, int] = defaultdict(int)
    for p in papers:
        if p["field"] != field or p.get(key) is None:
            continue
        if scope == "excl_pds" and p["is_pds"]:
            continue
        j = p["issn_l"] or p["journal"]
        vals[j] = float(p[key])
        cnt[j] += 1
    order = sorted(vals)
    return (np.array([vals[j] for j in order], dtype=float),
            np.array([cnt[j] for j in order], dtype=float))


def weighted_median(v: np.ndarray, w: np.ndarray) -> float:
    """Median of np.repeat(v, w) for integer weights (identical to the paper-level median)."""
    o = np.argsort(v, kind="mergesort")
    v, w = v[o], w[o]
    cw = np.cumsum(w)
    n = cw[-1]
    if int(n) % 2 == 1:
        return float(v[np.searchsorted(cw, (n + 1) / 2)])
    lo = v[np.searchsorted(cw, n / 2)]
    hi = v[np.searchsorted(cw, n / 2 + 1)]
    return float((lo + hi) / 2)


def vda(a: np.ndarray, b: np.ndarray) -> float:
    """Vargha–Delaney A = P(a > b) + 0.5 P(a = b)."""
    gt = (a[:, None] > b[None, :]).sum()
    eq = (a[:, None] == b[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(a) * len(b)))


def boot_p(d: np.ndarray) -> float:
    """Two-sided percentile-bootstrap p-value for H0: difference = 0, with +1 correction."""
    B = len(d)
    lo = (np.sum(d <= 0) + 1) / (B + 1)
    hi = (np.sum(d >= 0) + 1) / (B + 1)
    return float(min(1.0, 2 * min(lo, hi)))


def robustness_checks(papers: list[dict]) -> tuple[dict, list[dict]]:
    rng = np.random.default_rng(ROBUST_SEED)
    out: dict = {
        "description": (
            "Robustness to non-independence of papers sharing one journal-level value. "
            "(1) Journal-level (deduplicated) analysis: each unique journal in a field counts once with its "
            "journal metric; two-sided Mann-Whitney U and Vargha-Delaney A. (2) Journal-clustered bootstrap: "
            f"B = {ROBUST_B} resamples of journals with replacement within each field (seed {ROBUST_SEED}), "
            "each sampled journal weighted by its paper count in that field; 95% percentile CIs for the "
            "paper-weighted median and mean, pairwise differences (first minus second field) and two-sided "
            "bootstrap p-values p = min(1, 2 min[(#d<=0 + 1)/(B+1), (#d>=0 + 1)/(B+1)])."
        ),
        "seed": ROBUST_SEED,
        "B": ROBUST_B,
    }
    rows: list[dict] = []
    for key, mname in ROBUST_METRICS:
        out[mname] = {}
        for scope, sname in ROBUST_SCOPES:
            clus = {f: journal_clusters(papers, key, f, scope) for f in FIELD_ORDER}
            jl: dict = {"fields": {}, "mannwhitney": {}}
            for f in FIELD_ORDER:
                v, w = clus[f]
                q25, q75 = float(np.percentile(v, 25)), float(np.percentile(v, 75))
                jl["fields"][f] = {"n_journals": int(len(v)), "n_papers": int(w.sum()),
                                   "median": float(np.median(v)), "q25": q25, "q75": q75,
                                   "iqr": q75 - q25, "mean": float(np.mean(v))}
                for stat in ("median", "q25", "q75", "iqr", "mean"):
                    rows.append({"metric": mname, "scope": sname, "analysis": "journal_level",
                                 "group": f, "statistic": stat, "n_journals_a": len(v),
                                 "n_papers_a": int(w.sum()), "estimate": jl["fields"][f][stat]})
            boots: dict = {}
            cb: dict = {"fields": {}, "differences": {}}
            for f in FIELD_ORDER:
                v, w = clus[f]
                k = len(v)
                med = np.empty(ROBUST_B)
                mean = np.empty(ROBUST_B)
                for b in range(ROBUST_B):
                    idx = rng.integers(0, k, size=k)
                    vv, ww = v[idx], w[idx]
                    med[b] = weighted_median(vv, ww)
                    mean[b] = float(np.dot(vv, ww) / ww.sum())
                boots[f] = {"median": med, "mean": mean}
                est = {"median": weighted_median(v, w), "mean": float(np.dot(v, w) / w.sum())}
                cb["fields"][f] = {"n_journals": int(k), "n_papers": int(w.sum())}
                for stat in ("median", "mean"):
                    lo, hi = np.percentile(boots[f][stat], [2.5, 97.5])
                    cb["fields"][f][stat] = {"estimate": est[stat], "ci95": [float(lo), float(hi)]}
                    rows.append({"metric": mname, "scope": sname, "analysis": "cluster_bootstrap",
                                 "group": f, "statistic": stat, "n_journals_a": k,
                                 "n_papers_a": int(w.sum()), "estimate": est[stat],
                                 "ci95_low": float(lo), "ci95_high": float(hi)})
            for i, a in enumerate(FIELD_ORDER):
                for b_ in FIELD_ORDER[i + 1:]:
                    pair = f"{a}|{b_}"
                    va, wa = clus[a]
                    vb, wb = clus[b_]
                    res = mannwhitneyu(va, vb, alternative="two-sided")
                    A = vda(va, vb)
                    jl["mannwhitney"][pair] = {"U": float(res.statistic), "p": float(res.pvalue),
                                               "A": A, "n1": int(len(va)), "n2": int(len(vb))}
                    rows.append({"metric": mname, "scope": sname, "analysis": "journal_level_mannwhitney",
                                 "group": pair, "statistic": "U", "n_journals_a": len(va),
                                 "n_journals_b": len(vb), "n_papers_a": int(wa.sum()), "n_papers_b": int(wb.sum()),
                                 "estimate": float(res.statistic), "p": float(res.pvalue), "A": A})
                    cb["differences"][pair] = {}
                    for stat in ("median", "mean"):
                        d = boots[a][stat] - boots[b_][stat]
                        est = cb["fields"][a][stat]["estimate"] - cb["fields"][b_][stat]["estimate"]
                        lo, hi = np.percentile(d, [2.5, 97.5])
                        pb = boot_p(d)
                        cb["differences"][pair][stat] = {"estimate": est, "ci95": [float(lo), float(hi)], "p_boot": pb}
                        rows.append({"metric": mname, "scope": sname, "analysis": "cluster_bootstrap_difference",
                                     "group": pair, "statistic": f"{stat}_difference",
                                     "n_journals_a": len(va), "n_journals_b": len(vb),
                                     "n_papers_a": int(wa.sum()), "n_papers_b": int(wb.sum()),
                                     "estimate": est, "ci95_low": float(lo), "ci95_high": float(hi), "p": pb})
            out[mname][sname] = {"journal_level": jl, "cluster_bootstrap": cb}
    return out, rows


def joint_journal_table(papers: list[dict], key: str, scope: str):
    """Union of unique journals across all three fields: value (K,) and paper counts (K, 3).

    A journal publishing papers of several communities (e.g. PDS) is a single cluster whose
    per-field paper counts are resampled together, so shared-journal covariance is preserved.
    """
    vals: dict[str, float] = {}
    cnt: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for p in papers:
        if p.get(key) is None:
            continue
        if scope == "excl_pds" and p["is_pds"]:
            continue
        j = p["issn_l"] or p["journal"]
        vals[j] = float(p[key])
        cnt[j][FIELD_ORDER.index(p["field"])] += 1
    order = sorted(vals)
    return (np.array([vals[j] for j in order], dtype=float),
            np.array([cnt[j] for j in order], dtype=float))


def joint_bootstrap(papers: list[dict]) -> tuple[dict, list[dict]]:
    """Joint journal-clustered bootstrap (seed 42, B = 10,000).

    Journals are resampled with replacement from the union of all unique journals across the
    three communities; each resampled journal carries its paper counts in aging, catalytic and
    battery simultaneously. Paper-weighted medians/means are computed per field on every
    replicate, so between-field differences inherit the covariance induced by shared journals.
    """
    rng = np.random.default_rng(ROBUST_SEED)
    out: dict = {"description": joint_bootstrap.__doc__.strip().replace("\n    ", " "),
                 "seed": ROBUST_SEED, "B": ROBUST_B}
    rows: list[dict] = []
    for key, mname in ROBUST_METRICS:
        out[mname] = {}
        for scope, sname in ROBUST_SCOPES:
            v, C = joint_journal_table(papers, key, scope)
            K = len(v)
            boots = {f: {"median": np.full(ROBUST_B, np.nan), "mean": np.full(ROBUST_B, np.nan)} for f in FIELD_ORDER}
            for b in range(ROBUST_B):
                idx = rng.integers(0, K, size=K)
                vv, CC = v[idx], C[idx]
                for fi, f in enumerate(FIELD_ORDER):
                    w = CC[:, fi]
                    m = w > 0
                    if not m.any():
                        continue
                    boots[f]["median"][b] = weighted_median(vv[m], w[m])
                    boots[f]["mean"][b] = float(np.dot(vv[m], w[m]) / w[m].sum())
            blk: dict = {"n_journals_union": int(K), "fields": {}, "differences": {}}
            for fi, f in enumerate(FIELD_ORDER):
                w = C[:, fi]; m = w > 0
                est = {"median": weighted_median(v[m], w[m]), "mean": float(np.dot(v[m], w[m]) / w[m].sum())}
                blk["fields"][f] = {"n_journals": int(m.sum()), "n_papers": int(w.sum())}
                for stat in ("median", "mean"):
                    bs = boots[f][stat][~np.isnan(boots[f][stat])]
                    lo, hi = np.percentile(bs, [2.5, 97.5])
                    blk["fields"][f][stat] = {"estimate": est[stat], "ci95": [float(lo), float(hi)]}
                    rows.append({"metric": mname, "scope": sname, "analysis": "joint_cluster_bootstrap",
                                 "group": f, "statistic": stat, "n_journals_a": int(m.sum()),
                                 "n_journals_b": int(K), "n_papers_a": int(w.sum()), "estimate": est[stat],
                                 "ci95_low": float(lo), "ci95_high": float(hi)})
            for i, a in enumerate(FIELD_ORDER):
                for b_ in FIELD_ORDER[i + 1:]:
                    pair = f"{a}|{b_}"
                    blk["differences"][pair] = {}
                    for stat in ("median", "mean"):
                        d = boots[a][stat] - boots[b_][stat]
                        d = d[~np.isnan(d)]
                        est = blk["fields"][a][stat]["estimate"] - blk["fields"][b_][stat]["estimate"]
                        lo, hi = np.percentile(d, [2.5, 97.5])
                        pb = boot_p(d)
                        blk["differences"][pair][stat] = {"estimate": est, "ci95": [float(lo), float(hi)],
                                                          "p_boot": pb, "n_valid_replicates": int(len(d))}
                        rows.append({"metric": mname, "scope": sname, "analysis": "joint_cluster_bootstrap_difference",
                                     "group": pair, "statistic": f"{stat}_difference", "n_journals_a": int(K),
                                     "n_journals_b": int(K), "estimate": est, "ci95_low": float(lo),
                                     "ci95_high": float(hi), "p": pb})
            out[mname][sname] = blk
    return out, rows



def write_anchor_journals(papers: list[dict]) -> list[dict]:
    """Record exact 50th-percentile journals and close-to-mean representative venues.

    Median journals are the unique source at the paper-level median of OpenAlex
    2yr_mean_citedness. Mean-anchor journals are well-known venues present in
    the community sample and close to the paper-level mean (not the median).
    The selected representative for each community prefers a well-known journal
    with multiple papers over a singleton with a slightly smaller deviation.
    """
    from collections import defaultdict

    # Paper-level means (OpenAlex 2yr_mean_citedness), already reported in Table 3.
    means = {"aging": 7.69, "catalytic": 11.15, "battery": 15.71}
    # Selected representative closest-to-mean journals (ISSN-L).
    chosen = {
        "aging": "0165-2370",       # Journal of Analytical and Applied Pyrolysis, 7.63, n=4
        "catalytic": "1463-9262",   # Green Chemistry, 10.73, n=16
        "battery": "2095-4956",     # Journal of Energy Chemistry, 16.61, n=7
    }
    rows: list[dict] = []
    by_field: dict[str, list[dict]] = defaultdict(list)
    for p in papers:
        by_field[p["field"]].append(p)

    def pack(field, scope, role, name, issn, val, n, target, note):
        return {
            "field": field,
            "scope": scope,
            "role": role,
            "journal": name,
            "issn_l": issn or "",
            "oa_2yr": None if val is None else round(float(val), 4),
            "n_papers": n,
            "target": None if target is None else round(float(target), 4),
            "abs_diff_from_target": None if (val is None or target is None) else round(abs(float(val) - float(target)), 4),
            "note": note,
        }

    for field in FIELD_ORDER:
        items = [p for p in by_field[field] if p.get("oa_2yr") is not None]
        for scope, subset, label in (
            ("all", items, "all papers"),
            ("excl_pds", [p for p in items if not p.get("is_pds")], "excluding PDS"),
        ):
            if not subset:
                continue
            vals = sorted(subset, key=lambda p: (p["oa_2yr"], p.get("journal") or ""))
            n = len(vals)
            if n % 2 == 1:
                mid = [vals[n // 2]]
                med = mid[0]["oa_2yr"]
            else:
                mid = [vals[n // 2 - 1], vals[n // 2]]
                med = 0.5 * (mid[0]["oa_2yr"] + mid[1]["oa_2yr"])
            at = [p for p in subset if abs(p["oa_2yr"] - med) < 1e-9]
            # unique journals sitting at the median value
            jn: dict[str, dict] = {}
            for p in at:
                issn = p.get("issn_l") or ""
                jn.setdefault(issn, {"name": p.get("journal") or p.get("source_name") or "", "n": 0, "val": p["oa_2yr"]})
                jn[issn]["n"] += 1
                if not jn[issn]["name"]:
                    jn[issn]["name"] = p.get("journal") or ""
            # If attach_metrics uses different keys, recover from first paper
            if not jn:
                continue
            for issn, info in jn.items():
                rows.append(pack(field, scope, "median_journal", info["name"] or issn, issn, info["val"], info["n"], med,
                                 f"journal at the paper-level median ({label})"))

        # Close-to-mean inventory and selected representative (all papers).
        mean = means[field]
        journals: dict[str, dict] = {}
        for p in items:
            issn = p.get("issn_l") or ""
            name = p.get("journal") or p.get("source_name") or issn
            rec = journals.setdefault(issn, {"name": name, "val": p["oa_2yr"], "n": 0})
            rec["n"] += 1
        # absolute closest (any n)
        closest = sorted(journals.values(), key=lambda j: (abs(j["val"] - mean), -j["n"], j["name"]))
        if closest:
            j = closest[0]
            issn = next(k for k, v in journals.items() if v is j)
            rows.append(pack(field, "all", "closest_to_mean_any", j["name"], issn, j["val"], j["n"], mean,
                             "numerically closest journal of any size (may be a singleton)"))
        # selected representative
        issn = chosen[field]
        if issn in journals:
            j = journals[issn]
            rows.append(pack(field, "all", "closest_to_mean_representative", j["name"], issn, j["val"], j["n"], mean,
                             "well-known journal close to the mean, preferring multiple papers in the sample"))

    # PDS tied block in aging and same-percentile equivalents in the other samples.
    eq = _pds_percentile_equivalence(papers)
    rows.append(pack(
        "aging", "all", "pds_block_n_lt", "Polymer Degradation and Stability", "0141-3910",
        8.71, eq["n_lt"], eq["p_lt"],
        "papers strictly below PDS, target is the start percentile of the tied block",
    ))
    rows.append(pack(
        "aging", "all", "pds_block_n_le", "Polymer Degradation and Stability", "0141-3910",
        8.71, eq["n_le"], eq["p_le"],
        "papers at or below PDS, target is the end percentile of the tied block",
    ))
    rows.append(pack(
        "aging", "all", "pds_block_n_gt", "Polymer Degradation and Stability", "0141-3910",
        8.71, eq["n_gt"], eq["p_mid"],
        "papers strictly above PDS, target is the midpoint percentile of the tied block",
    ))
    rows.append(pack(
        "aging", "all", "pds_midpoint_percentile", "Polymer Degradation and Stability", "0141-3910",
        eq["p_mid"], eq["n_eq"], 66.9,
        "exact midpoint percentile 66.875, rounded to 66.9 for figure labels",
    ))
    for field, rec in eq["equivalents"].items():
        rows.append(pack(
            field, "all", "pds_midpoint_equivalent", rec["journal"], rec["issn_l"],
            rec["oa_2yr"], rec["n_papers"], eq["p_mid"],
            "journal at the midpoint percentile of the PDS block in the aging sample",
        ))

    path = OUT / "journal_impact_anchors.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {path}", flush=True)
    return rows


def write_robustness_csv(rows: list[dict]) -> None:
    path = OUT / "journal_impact_robustness.csv"
    cols = ["metric", "scope", "analysis", "group", "statistic", "n_journals_a", "n_journals_b",
            "n_papers_a", "n_papers_b", "estimate", "ci95_low", "ci95_high", "p", "A"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols)
        wr.writeheader()
        for r in rows:
            o = {}
            for c in cols:
                v = r.get(c, "")
                if c == "p" and v != "":
                    o[c] = f"{v:.6e}"
                elif isinstance(v, float):
                    o[c] = f"{v:.6f}"
                else:
                    o[c] = v
            wr.writerow(o)
    print(f"Wrote {path}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--fetch", action="store_true", help="Fetch OpenAlex source stats if the cache is missing.")
    args = parser.parse_args(argv)

    papers = load_papers()
    sources = load_oa_sources(fetch=args.fetch)
    scimago = load_scimago()
    papers = attach_metrics(papers, sources, scimago)

    jrows = journal_rows(papers, sources, scimago)
    write_journal_csv(jrows)
    summary = build_summary(papers)
    write_summary_csv(summary)
    write_tier_shares_csv(summary)
    robust, robust_rows = robustness_checks(papers)
    joint, joint_rows = joint_bootstrap(papers)
    robust["joint_cluster_bootstrap"] = joint
    robust_rows.extend(joint_rows)
    summary["robustness"] = robust
    write_robustness_csv(robust_rows)
    update_summary_json(summary)
    if not V2: write_anchor_journals(papers)

    # Console recap (OpenAlex primary)
    print("\n=== OpenAlex 2yr_mean_citedness  (window: 2025 cites / 2023–2024 works) ===")
    for scope, key in (("ALL", "all"), ("EXCL PDS", "excluding_PDS")):
        print(f"  [{scope}]")
        for f in FIELD_ORDER:
            d = summary["openalex_2yr"][key][f]
            print(
                f"    {f:10s} n={d['n']:3d}/{d['n_papers_in_scope']:3d}  "
                f"median={d['median']:.2f}  IQR=[{d['q25']:.2f}–{d['q75']:.2f}]  "
                f"mean={d['mean']:.2f}±{d['sd']:.2f}  "
                f"≥10={d['pct_ge_10']:.1f}%  ≥15={d['pct_ge_15']:.1f}%"
            )
    print("  Mann–Whitney U (all papers):")
    for k, v in summary["openalex_2yr"]["mannwhitney_all"].items():
        print(f"    {k}: U={v['U']:.1f}  p={v['p']:.3e}  {stars(v['p'])}")
    print("  Mann–Whitney U (excl. PDS):")
    for k, v in summary["openalex_2yr"]["mannwhitney_excluding_PDS"].items():
        print(f"    {k}: U={v['U']:.1f}  p={v['p']:.3e}  {stars(v['p'])}")
    print(
        "  Coverage OpenAlex:",
        {f: summary["coverage_openalex_2yr"][f] for f in [*FIELD_ORDER, "all"]},
    )
    print(
        "  Coverage SCImago cites/doc:",
        {f: summary["coverage_scimago_cites_doc_2yr"][f] for f in [*FIELD_ORDER, "all"]},
    )

    print("  Robustness (journal-level MW; clustered bootstrap B=%d, seed=%d):" % (ROBUST_B, ROBUST_SEED))
    for mname in ("openalex_2yr_mean_citedness", "scimago_2025_cites_per_doc_2yr"):
        for sname in ("all", "excluding_PDS"):
            r = summary["robustness"][mname][sname]
            for pair, v in r["journal_level"]["mannwhitney"].items():
                dm = r["cluster_bootstrap"]["differences"][pair]["median"]
                print(f"    {mname[:8]} {sname:13s} {pair:18s} n_j={v['n1']}/{v['n2']} U={v['U']:.1f} "
                      f"p={v['p']:.3e} A={v['A']:.3f} | dMedian={dm['estimate']:.2f} "
                      f"CI=[{dm['ci95'][0]:.2f}, {dm['ci95'][1]:.2f}] p_boot={dm['p_boot']:.4g}")
    if V2:
        return 0
    plot_impact(papers, summary, ROOT / "figures" / "journal_impact.png", english=False)
    plot_impact(papers, summary, ROOT / "figures" / "journal_impact_en.png", english=True)
    plot_journal_anchors(ROOT / "figures" / "journal_anchors.png", english=False)
    plot_journal_anchors(ROOT / "figures" / "journal_anchors_en.png", english=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
