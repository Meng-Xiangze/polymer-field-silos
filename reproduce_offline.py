#!/usr/bin/env python3
"""Fully offline reproduction of all statistics and figures from snapshot/works_*.jsonl.

Zero OpenAlex API calls or API keys required. Reads the 973-paper frozen snapshot
(400 aging, 309 catalytic, 264 battery) containing authorships, referenced_works,
and abstract_inverted_index, and regenerates all CSVs, JSON summaries, and
publication-grade figures 1–4 (English + Chinese, PNG + PDF + SVG).
"""
from __future__ import annotations

import json
from pathlib import Path

import analyze_overlap as ao
import analyze_methods_objects as amo
import analyze_journals as aj
import analyze_journal_impact as aji

ROOT = Path(__file__).resolve().parent
SNAP = ROOT / "snapshot"


def load_snapshot() -> dict[str, list[dict]]:
    trimmed: dict[str, list[dict]] = {}
    for f in ao.FIELD_ORDER:
        path = SNAP / f"works_{f}.jsonl"
        if not path.exists():
            raise FileNotFoundError(f"Missing snapshot file: {path}")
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
    summary = ao.compute(trimmed)
    ao.plot_summary(summary, ROOT / "overlap_summary.png", english=False)
    ao.plot_summary(summary, ROOT / "overlap_summary_en.png", english=True)

    # 2. Method & research-object element overlap + Figure 2 (from snapshot abstracts)
    samples = {}
    for f in ao.FIELD_ORDER:
        rows = []
        for w in trimmed[f]:
            title = w.get("title") or ""
            abs_txt = amo.reconstruct_abstract(w.get("abstract_inverted_index"))
            rows.append({
                "openalex_id": w["id"].rsplit("/", 1)[-1],
                "title": title,
                "abstract": abs_txt,
                "has_abstract": bool(abs_txt.strip()),
                "text": (title + " " + abs_txt).strip(),
                "text_all": (title + " " + abs_txt).strip(),
                "text_title": title,
            })
        samples[f] = rows
    cov = amo.coverage(samples)
    m_stats, _ = amo.prevalence_table(samples, amo.METHODS_C, use_abstract_subset=True)
    o_stats, _ = amo.prevalence_table(samples, amo.OBJECTS_C, use_abstract_subset=True)
    m_metrics, _ = amo.pairwise_metrics(m_stats, amo.METHODS_C)
    o_metrics, _ = amo.pairwise_metrics(o_stats, amo.OBJECTS_C)
    amo.write_long_csv(ROOT / "results/method_prevalence.csv", m_stats, amo.METHODS_C, cov, "method")
    amo.write_long_csv(ROOT / "results/object_element_prevalence.csv", o_stats, amo.OBJECTS_C, cov, "object")
    amo.write_overlap_csv(ROOT / "results/method_overlap.csv", m_metrics, amo.METHODS_C, "method")
    amo.write_overlap_csv(ROOT / "results/object_element_overlap.csv", o_metrics, amo.OBJECTS_C, "object")
    amo.plot_method_object(summary, m_metrics, o_metrics, m_stats, o_stats, cov, ROOT / "method_object_overlap.png")
    amo.plot_method_object_en(summary, m_metrics, o_metrics, m_stats, o_stats, ROOT / "method_object_overlap_en.png")

    # 3. Journal distribution & overlap + Figure 3
    aj.main()

    # 4. Unified-year journal impact + Figure 4 (cached OpenAlex / SCImago only)
    aji.main()
    print("Offline reproduction complete (zero network calls).", flush=True)


if __name__ == "__main__":
    main()
