#!/usr/bin/env python3
"""Fully offline reproduction of all statistics and figures from the frozen snapshot.

No OpenAlex API calls or API keys are needed. Reads data/snapshot/works_{aging,catalytic,battery}.jsonl,
the seeded random samples of the symmetric v2 design (1,000 Polymer aging, 1,000 Chemical recycling and
all 93 Battery aging works, 2020 to 2026) with authorships, referenced_works and abstract_inverted_index.
The snapshot and the qualifying pools are deposited at Zenodo (https://doi.org/10.5281/zenodo.24708400).

Steps: (1) author and cross-citation overlap, Figure 1; (2) method and research-object profiles,
Figure 2; (3) journal shares and overlap, Figure 3; (4) unified-window journal citedness with OpenAlex
and SCImago 2025 (requires data/scimagojr_2025.csv, see README); (5) sensitivity analyses written by
analyze_sensitivity.py. Pool-level citation, full-pool statistics and Figures 4 to 6 are produced by
cross_citation_pools.py, impact_stats.py, plot_impact.py and plot_journal_cards.py (see README).
"""
from __future__ import annotations

import json
from pathlib import Path

import analyze_overlap as ao
import analyze_methods_objects as amo
import analyze_journals as aj
import analyze_journal_impact as aji
import analyze_sensitivity as asens

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "snapshot"


def load_snapshot() -> dict[str, list[dict]]:
    trimmed: dict[str, list[dict]] = {}
    for f in ao.FIELD_ORDER:
        path = SNAP / f"works_{f}.jsonl"
        if not path.exists():
            raise FileNotFoundError(f"Missing snapshot file: {path}. Download the frozen snapshot from Zenodo (https://doi.org/10.5281/zenodo.24708400) and decompress it into data/snapshot/.")
        trimmed[f] = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    return trimmed


def main() -> None:
    trimmed = load_snapshot()
    print("Loaded offline snapshot:", {f: len(trimmed[f]) for f in ao.FIELD_ORDER}, flush=True)

    # 1. Author & cross-citation overlap + Figure 1
    for f in ao.FIELD_ORDER:
        trimmed[f].sort(key=lambda w: (-(w.get("cited_by_count") or 0), w.get("id")))
    summary = ao.compute(trimmed)
    ao.write_outputs(trimmed, summary, {"design": "v2 symmetric: OpenAlex title_and_abstract retrieval 2020-2026, local three-class filter (data/filter_terms.py), dedup, seeded random sample 20261201 (n=1000 per pool, Battery aging pool used in full, n=93)"}, sum(len(v) for v in trimmed.values()))
    ao.plot_summary(summary, ROOT / "figures" / "overlap_summary.png", english=False)
    ao.plot_summary(summary, ROOT / "figures" / "overlap_summary_en.png", english=True)

    # 2. Method & research-object element overlap + Figure 2
    # Keyword matching is performed on reconstructed abstracts only (titles are
    # excluded to avoid circularity with title-based corpus selection).
    samples = amo.samples_from_works(trimmed)
    cov = amo.coverage(samples)
    m_stats, _ = amo.prevalence_table(samples, amo.METHODS_C, use_abstract_subset=True)
    o_stats, _ = amo.prevalence_table(samples, amo.OBJECTS_C, use_abstract_subset=True)
    m_stats_all, _ = amo.prevalence_table(samples, amo.METHODS_C, use_abstract_subset=False)
    o_stats_all, _ = amo.prevalence_table(samples, amo.OBJECTS_C, use_abstract_subset=False)
    m_metrics, _ = amo.pairwise_metrics(m_stats, amo.METHODS_C)
    o_metrics, _ = amo.pairwise_metrics(o_stats, amo.OBJECTS_C)
    amo.write_long_csv(ROOT / "results/method_prevalence.csv", m_stats, amo.METHODS_C, cov, "method")
    amo.write_long_csv(ROOT / "results/object_element_prevalence.csv", o_stats, amo.OBJECTS_C, cov, "object")
    amo.write_overlap_csv(ROOT / "results/method_overlap.csv", m_metrics, amo.METHODS_C, "method")
    amo.write_overlap_csv(ROOT / "results/object_element_overlap.csv", o_metrics, amo.OBJECTS_C, "object")
    amo.write_taxonomies()
    # Keep results/summary.json consistent with the CSVs written above.
    # ao.compute() just rewrote summary.json (author/citation only), so this
    # merge must run here; later journal steps only add their own keys.
    amo.update_summary_methods_objects(
        cov,
        m_metrics,
        o_metrics,
        m_stats,
        o_stats,
        method_stats_all=m_stats_all,
        object_stats_all=o_stats_all,
        summary_path=ROOT / "results/summary.json",
    )
    amo.plot_method_object(summary, m_metrics, o_metrics, m_stats, o_stats, cov, ROOT / "figures" / "method_object_overlap.png")
    amo.plot_method_object_en(summary, m_metrics, o_metrics, m_stats, o_stats, ROOT / "figures" / "method_object_overlap_en.png")

    # 3. Journal distribution & overlap + Figure 3
    aj.main()

    # 4. Unified-window journal citedness + Figures 4 to 6 (cached OpenAlex, local SCImago file)
    if not aji.scimago_available():
        print(aji.SCIMAGO_MISSING_MSG, flush=True)
        print("Stopped after step 3. Outputs for Figures 1 to 3 are complete.", flush=True)
        raise SystemExit(1)
    aji.main([])
    # Redraw Figure 3: its rows are sorted by the journal values written in step 4
    # (results/journal_impact_by_journal.csv), which do not exist yet on a first run.
    aj.main()

    # 5. Sensitivity analyses (similarity decomposition, citation breadth vs.
    # intensity, strict battery subset, aging–recycling boundary audit,
    # abstract-availability bias, article/review split, case studies)
    asens.main()
    print("Offline reproduction complete (zero network calls).", flush=True)


if __name__ == "__main__":
    main()
