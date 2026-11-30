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
from matplotlib import font_manager
from scipy.stats import mannwhitneyu

import analyze_overlap as ao
from journal_style import FIELD_COLORS, OKABE, panel_label, setup_style, thin_spines

ROOT = ao.ROOT
OUT = ao.OUT
SNAP = ROOT / "snapshot"
FIELD_ORDER = ao.FIELD_ORDER
QUERIES = ao.QUERIES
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
            raise FileNotFoundError(f"Missing snapshot: {path}")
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
        r = sess.get(url, timeout=60)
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
            Path("/tmp/scimago/scimagojr_2025_ukzn.csv"),
            ROOT / "data" / "scimagojr_2025.csv",
        ):
            if cand.exists() and cand.stat().st_size > 100_000:
                rows = build_scimago_matched(cand)
                with SCIMAGO_MATCHED.open("w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                    w.writeheader()
                    w.writerows(rows)
                break
    out: dict[str, dict] = {}
    if SCIMAGO_MATCHED.exists():
        with SCIMAGO_MATCHED.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                out[row["issn_l"]] = row
    return out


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
    path = OUT / "journal_impact_by_journal.csv"
    fields = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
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


def _bracket(ax, x1, x2, y, text, dh=0.7):
    ax.plot([x1, x1, x2, x2], [y - dh, y, y, y - dh], color="#333333", lw=0.6, clip_on=False)
    ax.text((x1 + x2) / 2.0, y + 0.15, text, ha="center", va="bottom", fontsize=6.5, color="#1a1a1a")


from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch
from matplotlib.path import Path as MplPath

SERIF_REG = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Regular.ttf"
SERIF_BD = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Bold.ttf"
SERIF_SMBD = "/usr/share/fonts/truetype/sand-box/custom/Source Serif Pro/SourceSerifPro-Semibold.ttf"


def _register_cover_fonts() -> dict[str, FontProperties]:
    for fp in (SERIF_REG, SERIF_BD, SERIF_SMBD):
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


def _draw_seal(ax, cx, cy, r, value: float, english: bool, fonts: dict) -> None:
    """Publication-style starburst seal with 2-yr citedness and the numeric score."""
    outer = _star_path(cx, cy, r, r * 0.70, n=16)
    inner = _star_path(cx, cy, r * 0.90, r * 0.64, n=16)
    ax.add_patch(PathPatch(outer, facecolor="#5C3B12", edgecolor="#2A1A08", lw=0.6, zorder=8, joinstyle="miter"))
    ax.add_patch(PathPatch(inner, facecolor="#E8C56B", edgecolor="#8A5A14", lw=0.4, zorder=9, joinstyle="miter"))
    ax.add_patch(Circle((cx, cy), r * 0.60, facecolor="#F7EFD4", edgecolor="#8A5A14", lw=0.45, zorder=10))
    ax.add_patch(Circle((cx, cy), r * 0.54, facecolor="#F7EFD4", edgecolor="#5C3B12", lw=0.4, zorder=10))
    if english:
        line1, line2 = "2-YR", "CITEDNESS"
        f1, f2 = 4.6, 3.7
    else:
        line1, line2 = "两年", "篇均被引"
        f1, f2 = 4.5, 3.6
    ax.text(cx, cy + r * 0.30, line1, ha="center", va="center", fontsize=f1,
            fontproperties=fonts["sans_b"], color="#2A1A08", zorder=11)
    ax.text(cx, cy + r * 0.10, line2, ha="center", va="center", fontsize=f2,
            fontproperties=fonts["sans_b"], color="#2A1A08", zorder=11)
    ax.text(cx, cy - r * 0.20, f"{value:.2f}", ha="center", va="center", fontsize=8.8,
            fontproperties=fonts["serif_b"], color="#1A1206", zorder=11)


# Stylized typographic "covers". Invented geometric motifs only: no publisher
# logos, wordmarks, or real journal cover art (copyright / trade dress).
COVER_SPECS = [
    {
        "issn": "0141-3910",
        "value": 8.71,
        "abbrev": "PDS",
        "lines_en": ("POLYMER", "DEGRADATION", "AND STABILITY"),
        "lines_zh": ("聚合物降解", "与稳定性"),
        "kicker_en": "PDS",
        "kicker_zh": "PDS",
        "sub_en": "Aging, 49.75th–84th percentile\n(midpoint 66.9th)",
        "sub_zh": "老化，第 49.75–84 百分位\n（中点第 66.9 百分位）",
        "bg": "#2A4556",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "motif": "chain",
    },
    {
        "issn": "1463-9262",
        "value": 10.73,
        "abbrev": "Green Chem.",
        "lines_en": ("GREEN", "CHEMISTRY"),
        "lines_zh": ("绿色化学",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Chemical recycling,\n66.9th percentile",
        "sub_zh": "化学回收，第 66.9 百分位",
        "bg": "#1E3F34",
        "fg": "#F4F1EA",
        "accent": "#D9C48B",
        "motif": "hexagon",
    },
    {
        "issn": "1616-301X",
        "value": 18.54,
        "abbrev": "Adv. Funct. Mater.",
        "lines_en": ("ADVANCED", "FUNCTIONAL", "MATERIALS"),
        "lines_zh": ("先进功能材料",),
        "kicker_en": "",
        "kicker_zh": "",
        "sub_en": "Battery,\n66.9th percentile",
        "sub_zh": "电池，第 66.9 百分位",
        "bg": "#0E0E12",
        "fg": "#F4F1EA",
        "accent": "#E0C983",
        "motif": "grid",
    },
]


def _draw_motif(ax, motif, x0, y0, w, h, accent, fg):
    cx, cy = x0 + w / 2.0, y0 + h * 0.72
    if motif == "chain":
        n, rr, gap = 5, 0.028, 0.11
        xs = [cx + (i - (n - 1) / 2.0) * gap for i in range(n)]
        yy = y0 + h * 0.78
        ax.plot(xs, [yy] * n, color=accent, lw=0.8, zorder=4, solid_capstyle="round")
        for x in xs:
            ax.add_patch(Circle((x, yy), rr, facecolor="none", edgecolor=accent, lw=0.8, zorder=5))
    elif motif == "bars":
        yy = y0 + h * 0.80
        for i, ww in enumerate((0.46, 0.32, 0.20)):
            ax.plot(
                [cx - w * ww / 2, cx + w * ww / 2],
                [yy - i * 0.035, yy - i * 0.035],
                color=accent,
                lw=0.7,
                zorder=4,
                solid_capstyle="butt",
            )
    elif motif == "medallion":
        yy = y0 + h * 0.80
        ax.add_patch(Circle((cx, yy), 0.070, facecolor="none", edgecolor=accent, lw=0.7, zorder=4))
        ax.add_patch(Circle((cx, yy), 0.048, facecolor="none", edgecolor=accent, lw=0.45, zorder=4))
        star = _star_path(cx, yy, 0.028, 0.012, n=8)
        ax.add_patch(PathPatch(star, facecolor=accent, edgecolor=accent, lw=0.2, zorder=5))
    elif motif == "hexagon":
        yy = y0 + h * 0.80
        rr = 0.055
        angs = np.linspace(0, 2 * np.pi, 7) + np.pi / 6.0
        ax.plot(cx + rr * np.cos(angs), yy + rr * np.sin(angs), color=accent, lw=0.8, zorder=4, solid_capstyle="round")
        ax.add_patch(Circle((cx, yy), 0.016, facecolor="none", edgecolor=accent, lw=0.55, zorder=4))
    elif motif == "grid":
        yy = y0 + h * 0.80
        s, g = 0.026, 0.010
        for dx in (-1, 1):
            for dy in (-1, 1):
                ax.add_patch(
                    FancyBboxPatch(
                        (cx + dx * (s + g) / 2.0 - s / 2.0, yy + dy * (s + g) / 2.0 - s / 2.0),
                        s, s, boxstyle="square,pad=0", facecolor="none", edgecolor=accent, linewidth=0.6, zorder=4,
                    )
                )
    elif motif == "banner":
        # Drawn with the subtitle band in the cover body.
        pass


def _draw_cover(ax, x0, y0, w, h, spec, english: bool, fonts: dict) -> None:
    bg, fg, accent = spec["bg"], spec["fg"], spec["accent"]
    # Outer board and inner typographic frame (invented, not a facsimile).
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
    inset = 0.035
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
    _draw_motif(ax, spec["motif"], x0, y0, w, h, accent, fg)

    kicker = spec["kicker_en"] if english else spec["kicker_zh"]
    if kicker:
        ax.text(
            x0 + w / 2.0,
            y0 + h * 0.90,
            kicker,
            ha="center",
            va="center",
            color=accent,
            fontsize=5.2,
            fontproperties=fonts["serif_sb"],
            zorder=6,
        )

    lines = spec["lines_en"] if english else spec["lines_zh"]
    sublines = (spec.get("sublines_en") if english else spec.get("sublines_zh")) or ()
    # Title block sits in the middle/lower half, leaving the top-right free for the seal.
    n_lines = len(lines)
    title_fp = fonts["serif_b"] if english else fonts["cjk_b"]
    if n_lines == 1 and len(lines[0]) <= 8:
        title_size = 11.0 if english else 8.5
        title_y = y0 + h * 0.50
    elif n_lines == 1:
        title_size = 7.0 if english else 7.4
        title_y = y0 + h * 0.52
    else:
        title_size = 6.6 if english else 7.2
        title_y = y0 + h * (0.56 if not sublines else 0.52)

    # For multi-line English titles, stack with tight leading.
    if n_lines == 1:
        ax.text(
            x0 + w / 2.0,
            title_y,
            lines[0],
            ha="center",
            va="center",
            color=fg,
            fontsize=title_size,
            fontproperties=title_fp,
            zorder=6,
        )
    else:
        # Manual stack so CJK and Latin share the same visual center.
        span = 0.105 * (n_lines - 1)
        top = title_y + span / 2.0
        for i, line in enumerate(lines):
            ax.text(
                x0 + w / 2.0,
                top - i * 0.105,
                line,
                ha="center",
                va="center",
                color=fg,
                fontsize=title_size,
                fontproperties=title_fp,
                zorder=6,
            )

    if sublines:
        base = title_y - (0.105 * (n_lines - 1) / 2.0 if n_lines > 1 else 0.0) - 0.12
        # Banner band for Angewandte (and a thin rule otherwise).
        if spec["motif"] == "banner":
            band_h = 0.085
            ax.add_patch(
                FancyBboxPatch(
                    (x0 + inset * 1.6, base - band_h / 2.0),
                    w - 3.2 * inset,
                    band_h,
                    boxstyle="square,pad=0",
                    facecolor=accent,
                    edgecolor="none",
                    linewidth=0,
                    zorder=5,
                )
            )
            ax.text(
                x0 + w / 2.0,
                base,
                sublines[0],
                ha="center",
                va="center",
                color=bg,
                fontsize=3.9,
                fontproperties=fonts["serif_b"],
                zorder=6,
            )
        else:
            for j, sl in enumerate(sublines):
                ax.text(
                    x0 + w / 2.0,
                    base - j * 0.070,
                    sl,
                    ha="center",
                    va="center",
                    color=accent,
                    fontsize=3.8,
                    fontproperties=fonts["serif_sb"],
                    zorder=6,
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


def _draw_panel_c(ax, fig, english: bool) -> None:
    fonts = _register_cover_fonts()
    ax.set_axis_off()
    bbox = ax.get_position()
    fig_w, fig_h = fig.get_size_inches()
    ax_w, ax_h = bbox.width * fig_w, bbox.height * fig_h
    xspan = 4.24
    yspan = xspan * ax_h / ax_w
    ax.set_xlim(0, xspan)
    ax.set_ylim(0, yspan)
    ax.set_aspect("equal", adjustable="box")

    n = len(COVER_SPECS)
    card_w, card_h = 0.86, 0.88
    seal_r = 0.185
    side = 0.22
    gap = (xspan - 2 * side - n * card_w) / (n - 1) if n > 1 else 0.0

    # Reserve a median-journal strip at the bottom and a header at the top.
    strip_h = 0.20
    header_h = 0.15
    y0 = strip_h + 0.26
    top_need = y0 + card_h + seal_r * 0.55
    if top_need > yspan - header_h:
        scale = (yspan - header_h - y0) / (card_h + seal_r * 0.55)
        card_h *= max(0.75, min(scale, 1.0))

    # Header (panel letter + title) inside the axes so it cannot collide with panel a.
    title = (
        "Same within-community percentile as PDS in aging"
        if english
        else "与老化样本中 PDS 相同百分位的期刊"
    )
    ax.text(
        0.0,
        yspan - 0.02,
        r"$\mathbf{c}$  " + title,
        ha="left",
        va="top",
        fontsize=8.5,
        fontproperties=fonts["sans_b"],
        color="#1a1a1a",
        zorder=7,
        clip_on=False,
    )

    for i, spec in enumerate(COVER_SPECS):
        x0 = side + i * (card_w + gap)
        _draw_cover(ax, x0, y0, card_w, card_h, spec, english, fonts)
        cx = x0 + card_w - 0.01
        cy = y0 + card_h - 0.01
        _draw_seal(ax, cx, cy, seal_r, spec["value"], english, fonts)
        sub = spec["sub_en"] if english else spec["sub_zh"]
        ax.text(
            x0 + card_w / 2.0,
            y0 - 0.055,
            sub,
            ha="center",
            va="top",
            fontsize=5.8,
            fontproperties=fonts["sans"],
            color="#1a1a1a",
            zorder=6,
            linespacing=1.15,
        )

    # Typographic median strip (panel a already carries the median callouts).
    ax.plot([0.08, xspan - 0.08], [0.155, 0.155], color="#BBBBBB", lw=0.5, zorder=4)
    if english:
        strip = (
            "Medians (panel a):  PDS 8.71 (aging and recycling)   ·   "
            "Eur. Polym. J. 6.89 (aging, excl. PDS)\n"
            "PNAS 10.61 (recycling, excl. PDS)   ·   "
            "Angew. Chem. Int. Ed. 16.64 (battery)"
        )
    else:
        strip = (
            "中位数（见图 a）：PDS 8.71（老化与回收）  ·  Eur. Polym. J. 6.89（老化，除 PDS）\n"
            "PNAS 10.61（回收，除 PDS）  ·  Angew. Chem. Int. Ed. 16.64（电池）"
        )
    ax.text(
        xspan / 2.0,
        0.02,
        strip,
        ha="center",
        va="bottom",
        fontsize=5.6,
        fontproperties=fonts["sans"],
        color="#333333",
        zorder=6,
        linespacing=1.25,
    )


def _median_callout(ax, x, y, text, ha="left", va="center", dx=0.0, dy=0.0):
    ax.text(
        x + dx,
        y + dy,
        text,
        ha=ha,
        va=va,
        fontsize=5.6,
        color="#1a1a1a",
        bbox=dict(facecolor="white", edgecolor="none", pad=0.55, alpha=0.90),
        zorder=5,
        clip_on=False,
    )


def plot_impact(papers: list[dict], summary: dict, out_path: Path, english: bool = True) -> None:
    setup_style()
    oa = paper_values(papers, {}, "oa_2yr")
    if english:
        t_a = "Journal 2-year impact"
        t_b = "Share by impact tier"
        t_c = "Median journals"
        ylab_a = "OpenAlex 2-year mean citedness"
        ylab_b = "% of papers"
        field_labs = {"aging": "Aging", "catalytic": "Chemical", "battery": "Battery"}
        all_lab, excl_lab = "all", "excl."
        tier_labs = ["<5", "5–10", "10–15", "≥15"]
        legend_all, legend_excl = "all papers", "excl. PDS"
        pds_lab, t15_lab = "PDS (8.71)", "tier ≥15"
        epj_lab, pnas_lab, angew_lab = "Eur. Polym. J. (6.89)", "PNAS (10.61)", "Angew. (16.64)"
    else:
        t_a = "期刊两年影响"
        t_b = "影响分层占比"
        t_c = "中位数期刊"
        ylab_a = "OpenAlex 两年篇均被引"
        ylab_b = "论文占比 %"
        field_labs = {k: QUERIES[k]["short_zh"] for k in FIELD_ORDER}
        all_lab, excl_lab = "全部", "除 PDS"
        tier_labs = ["<5", "5–10", "10–15", "≥15"]
        legend_all, legend_excl = "全部论文", "除 PDS"
        pds_lab, t15_lab = "PDS (8.71)", "≥15 档"
        epj_lab, pnas_lab, angew_lab = "Eur. Polym. J. (6.89)", "PNAS (10.61)", "Angew. (16.64)"

    fig = plt.figure(figsize=(7.2, 5.72), dpi=600)
    fig.patch.set_facecolor("white")

    # Top row: panels a (broken axis) and b. Bottom row: panel c (percentile-equivalent covers).
    y0, h = 0.518, 0.400
    gap = 0.018
    h_top = 0.090
    h_bot = h - h_top - gap
    ax_bot = fig.add_axes([0.085, y0, 0.50, h_bot])
    ax_top = fig.add_axes([0.085, y0 + h_bot + gap, 0.50, h_top], sharex=ax_bot)
    ax_b = fig.add_axes([0.66, y0, 0.25, h])
    ax_c = fig.add_axes([0.045, 0.022, 0.91, 0.388])

    # --- panel a (broken y-axis: 0-32 linear main + 36-72 outlier top) ---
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

    # Axis break slashes
    d_brk = 0.012
    brk_kw = dict(transform=ax_top.transAxes, color="#444444", clip_on=False, lw=0.7)
    ax_top.plot((-d_brk, +d_brk), (-0.06, +0.06), **brk_kw)
    brk_kw.update(transform=ax_bot.transAxes)
    ax_bot.plot((-d_brk, +d_brk), (1 - 0.018, 1 + 0.018), **brk_kw)

    # Reference lines distinguished by line style (dashed vs dotted), not colour alone.
    ax_bot.axhline(8.71, color="#555555", lw=0.7, ls="--", zorder=1.5)
    ax_bot.axhline(15.0, color="#333333", lw=0.7, ls=":", alpha=0.95, zorder=1.5)
    ax_bot.text(-0.36, 15.0 + 0.35, t15_lab, ha="left", va="bottom", fontsize=5.6, color="#333333")

    # Median-journal callouts sit in the two inter-group gaps, at the exact median levels.
    # Shared PDS median (aging all & recycling all) in the gap between the two groups.
    _median_callout(ax_bot, 1.02, 8.71, pds_lab, ha="center", va="bottom", dy=0.38)
    # Aging excl. PDS: European Polymer Journal, same gap, lower.
    _median_callout(ax_bot, 1.02, 6.89, epj_lab, ha="center", va="top", dy=-0.38)
    # Recycling excl. PDS: PNAS, in the gap before battery.
    _median_callout(ax_bot, 2.52, 10.61, pnas_lab, ha="center", va="top", dy=-0.38)
    # Battery median: Angewandte Chemie International Edition.
    _median_callout(ax_bot, 2.52, 16.64, angew_lab, ha="center", va="bottom", dy=0.38)

    # Pairwise significance brackets on top panel
    mw = summary["openalex_2yr"]["mannwhitney_all"]
    _bracket(ax_top, POS["aging_all"], POS["catalytic_all"], 61.5, stars(mw["aging|catalytic"]["p"]), dh=2.2)
    _bracket(ax_top, POS["catalytic_all"], POS["battery_all"], 61.5, stars(mw["catalytic|battery"]["p"]), dh=2.2)
    _bracket(ax_top, POS["aging_all"], POS["battery_all"], 68.5, stars(mw["aging|battery"]["p"]), dh=2.2)

    ax_bot.set_xticks(
        [POS["aging_all"], POS["aging_excl"], POS["catalytic_all"], POS["catalytic_excl"], POS["battery_all"]]
    )
    ax_bot.set_xticklabels([all_lab, excl_lab, all_lab, excl_lab, all_lab], fontsize=6.2)
    ax_bot.tick_params(axis="x", length=0, pad=2)
    for field, xmid in GROUP_MID.items():
        ax_bot.text(
            xmid,
            -0.10,
            field_labs[field],
            ha="center",
            va="top",
            fontsize=7.5,
            color="#1a1a1a",
            transform=ax_bot.get_xaxis_transform(),
            clip_on=False,
        )
    fig.text(0.022, y0 + h / 2.0, ylab_a, va="center", rotation="vertical", fontsize=8)
    handles = [
        Patch(facecolor="#666666", edgecolor="#666666", label=legend_all, alpha=0.9),
        Patch(facecolor="white", edgecolor="#666666", hatch="///", label=legend_excl),
    ]
    ax_bot.legend(handles=handles, loc="upper left", fontsize=6.3, frameon=False, handlelength=1.2)
    panel_label(ax_top, "a", t_a, x=-0.14, y=1.30)

    # --- panel b: stacked bars of impact tiers ---
    tier_colors = {
        "<5": "#D9D9D9",
        "5–10": OKABE["sky"],
        "10–15": OKABE["orange"],
        "≥15": OKABE["vermillion"],
    }
    bar_specs = [
        ("aging", "all", POS["aging_all"]),
        ("aging", "excl_pds", POS["aging_excl"]),
        ("catalytic", "all", POS["catalytic_all"]),
        ("catalytic", "excl_pds", POS["catalytic_excl"]),
        ("battery", "all", POS["battery_all"]),
    ]
    width = 0.36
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
            if lab == "≥15" and hgt >= 0.5:
                # Bold dark labels remain legible in greyscale print.
                ax_b.text(
                    x, 101.6, f"{hgt:.1f}%",
                    ha="center", va="bottom", fontsize=5.8,
                    color="#1a1a1a", fontweight="bold",
                    clip_on=False, zorder=3,
                )
            bottom += hgt

    ax_b.set_xticks(
        [POS["aging_all"], POS["aging_excl"], POS["catalytic_all"], POS["catalytic_excl"], POS["battery_all"]]
    )
    ax_b.set_xticklabels([all_lab, excl_lab, all_lab, excl_lab, all_lab], fontsize=6.2)
    ax_b.tick_params(axis="x", length=0, pad=2)
    for field, xmid in GROUP_MID.items():
        ax_b.text(
            xmid,
            -0.08 * 100,
            field_labs[field],
            ha="center",
            va="top",
            fontsize=7.5,
            color="#1a1a1a",
            clip_on=False,
        )
    ax_b.set_ylabel(ylab_b, fontsize=8)
    ax_b.set_ylim(0, 100)
    ax_b.set_xlim(-0.40, 3.40)
    ax_b.grid(axis="y", color="#E6E6E6", linewidth=0.5, zorder=0)
    ax_b.set_axisbelow(True)
    thin_spines(ax_b)
    ax_b.legend(
        handles=[Patch(facecolor=tier_colors[lab], edgecolor="none", label=lab) for lab in tier_labs],
        loc="upper left",
        fontsize=6.5,
        frameon=False,
        handlelength=1.0,
        bbox_to_anchor=(1.02, 1.0),
        borderpad=0.2,
        labelspacing=0.35,
    )
    panel_label(ax_b, "b", t_b, x=-0.24, y=1.06)

    # --- panel c: stylized typographic covers of the four median journals ---
    _draw_panel_c(ax_c, fig, english)

    fig.savefig(out_path, dpi=600, facecolor="white")
    fig.savefig(out_path.with_suffix(".pdf"), facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out_path.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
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
    robust, robust_rows = robustness_checks(papers)
    joint, joint_rows = joint_bootstrap(papers)
    robust["joint_cluster_bootstrap"] = joint
    robust_rows.extend(joint_rows)
    summary["robustness"] = robust
    write_robustness_csv(robust_rows)
    update_summary_json(summary)
    write_anchor_journals(papers)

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
    plot_impact(papers, summary, ROOT / "journal_impact.png", english=False)
    plot_impact(papers, summary, ROOT / "journal_impact_en.png", english=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
