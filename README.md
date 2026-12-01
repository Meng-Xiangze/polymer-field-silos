# One chemistry, three citation economies

Data, code, figures and manuscript text for the Scientometrics submission *One chemistry, three citation economies: Mechanistic commonality, epistemic fragmentation and evaluative asymmetry in polymer degradation research* (Xiangze Meng).

Three polymer degradation communities, **Polymer aging**, **Chemical recycling** and **Battery aging**, share chain scission, oxidation and hydrolysis chemistry but differ in application framing. The study compares their authors, citations, methods, journals and journal citedness using OpenAlex works published 2020–2026.

This version replaces the earlier pilot (seeded, PDS-anchored corpus of 400 / 309 / 264 papers, up to commit `fb6a414`). A common retrieval and filtering framework is now applied to all three communities (Battery aging carries one additional title condition).

## Layout

```
data/
  queries.md            OpenAlex queries per community
  filter_terms.py       local three-class filter, exclusions and Battery title rule
  snapshot/             frozen Battery aging pool and sample (pool_battery.jsonl, works_battery.jsonl)
scripts/
  stage1/               retrieval, record preparation, filtering, deduplication, sampling, snapshot
  *.py                  analyses and figures (see below)
results/
  stage1/               pool counts, qualifying lists with sample flags, duplicates, spot-check grades
  *.csv, *.json         analysis outputs
figures/                Figures 1–6 as SVG, English (*_en.svg) and Chinese
manuscript/             manuscript.md, ESM_1.md (Supplementary Information), cover_letter.txt
```

| Figure | File | Script |
|---|---|---|
| 1 Author and citation overlap | `figures/overlap_summary*.svg` | `scripts/analyze_overlap.py`, `scripts/reproduce_offline.py` |
| 2 Methods and research objects | `figures/method_object_overlap*.svg` | `scripts/analyze_methods_objects.py` |
| 3 Journal shares and overlap | `figures/journal_overlap*.svg` | `scripts/analyze_journals.py` |
| 4 Paper-level journal 2-yr citedness | `figures/journal_impact*.svg` | `scripts/plot_impact.py` |
| 5 Percentile matching curves | `figures/journal_anchors*.svg` | `scripts/plot_impact.py` |
| 6 Percentile matching as journal cards | `figures/journal_cards*.svg` | `scripts/plot_journal_cards.py` |

Journal-impact statistics and percentile matching: `scripts/impact_stats.py`. Cross-citation to the full pools: `scripts/cross_citation_pools.py`. Sensitivity checks: `scripts/analyze_sensitivity.py`. Shared helpers: `scripts/analyze_journal_impact.py`, `scripts/journal_style.py`.

## Design

- **Retrieval.** OpenAlex Works API (retrieved 1 December 2026), articles and reviews 2020–2026, title-and-abstract search per community (`data/queries.md`).
- **Local filter.** A work qualifies when its title and abstract contain a polymer term, a community-context term and an aging or degradation term, with salience scoring and exclusions (`data/filter_terms.py`). Battery aging also requires a polymer component (electrolyte, binder, separator and similar) in the title and excludes sulfurized PAN cathode studies and capacitor-only titles.
- **Deduplication** across communities and of preprint or edition twins (`results/stage1/duplicates_removed.csv`).
- **Pools and samples.** Qualifying pools of 3,791 / 5,324 / 93 works. Seeded random samples (seed 20261201) of 1,000 / 1,000 / all 93.
- **Precision spot-check.** 30 random qualifying works per community (seed 20261202), judged on title and abstract with one on-topic standard: a study of the community's topic in which a polymer is central and aging, degradation, recycling or stability in the sense of that community is addressed. Results 28/30, 27/30 and 28/30. Per-record grades: `results/stage1/spotcheck_aging.tsv`, `spotcheck_catalytic.tsv`, `spotcheck_battery.tsv` (columns `no`, `openalex_id`, `journal`, `title`, `grade`).
- **Journal citedness.** OpenAlex `2yr_mean_citedness` of the publishing journal, with SCImago 2025 Cites/Doc (2 years) and SJR as a second database (not redistributed, see **SCImago data**). This is neither Clarivate JIF nor Elsevier CiteScore. All summaries use medians and percentiles.
- **Tests.** Paper-level two-sided Mann–Whitney U with Vargha–Delaney A, journal-level tests and a journal-clustered bootstrap.
- **Percentile matching.** A reference journal's value is located in the Polymer aging distribution. Tied values occupy a range of percentiles and the midpoint is used. The value at the same percentile in the other two communities is read by linear interpolation and labelled with the nearest journal.

## Key results

| | Polymer aging | Chemical recycling | Battery aging |
|---|---|---|---|
| Qualifying pool / sample | 3,791 / 1,000 | 5,324 / 1,000 | 93 / 93 |
| Median 2-yr citedness | 4.8 | 7.6 | 8.3 |
| Share of papers in journals ≥ 15 | 0.7% | 11.8% | 26.1% |

- At most 0.92% of principal investigators are shared between any two communities.
- No Battery aging paper cites either other pool. 3.4% of Polymer aging and 4.4% of Chemical recycling papers cite the other community's pool.
- Mann–Whitney: Polymer aging vs Chemical recycling *p* = 2.5 × 10⁻⁴⁸, Polymer aging vs Battery aging *p* = 4.3 × 10⁻¹⁵, Chemical recycling vs Battery aging *p* = 0.021.
- Percentile matching (Fig. 6): *Polymer Degradation and Stability* (8.7, percentiles 86.7–91.9, midpoint 89.3) corresponds to *Angewandte Chemie International Edition* (16.6) and *Advanced Functional Materials* (18.5). *Polymer* (5.0, midpoint 52.8) corresponds to *Journal of Analytical and Applied Pyrolysis* (7.6) and *Nano Research* (8.9). *Macromolecules* (5.9, midpoint 62.1) corresponds to *Journal of Environmental Chemical Engineering* (8.5) and *Small* (10.9, interpolated value 10.6).

## Reproduce

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python scripts/stage1/pull.py && python scripts/stage1/pull_by_id.py   # OpenAlex retrieval into data/raw/
python scripts/stage1/prep.py                                           # data/raw/derived_records.jsonl
python scripts/stage1/filter_dedup_sample.py                            # results/stage1/
python scripts/stage1/build_snapshot.py                                 # data/snapshot/
python scripts/reproduce_offline.py                                     # offline analyses and figures
python scripts/cross_citation_pools.py                                  # citation to the full pools (Table S2c)
python scripts/impact_stats.py && python scripts/plot_impact.py && python scripts/plot_journal_cards.py
```

**Offline from the Zenodo deposit.** Unpack the deposit as its README describes, skip the `pull.py`, `pull_by_id.py`, `prep.py` and `build_snapshot.py` steps, and start at `filter_dedup_sample.py`, which rebuilds `results/stage1/` (including the deduplication map `duplicates_removed.csv`) from `data/raw/derived_records.jsonl`.

**Not tracked.** PNG, PDF and DOCX renderings are not tracked; the scripts write PNG/PDF next to the SVGs in `figures/`. The Polymer aging and Chemical recycling snapshots (`data/snapshot/pool_aging.jsonl`, `pool_catalytic.jsonl`, `works_aging.jsonl`, `works_catalytic.jsonl`, 11–68 MB each) and the raw API pulls are too large for this repository. They are deposited, gzipped and together with `data/raw/derived_records.jsonl` and the cached OpenAlex Sources records, at Zenodo (https://doi.org/10.5281/zenodo.24708400). Alternatively, rebuild them with the Stage 1 steps above, or refetch the exact records by the OpenAlex IDs listed in `results/stage1/qualifying_*.csv` (sample flag `in_sample`). SCImago data are not redistributed (see **SCImago data** below).

**API key.** An optional OpenAlex API key is read only from the `OPENALEX_API_KEY` environment variable and is never written to disk. OpenAlex values change over time, so a fresh pull will differ slightly from the frozen results.

The shared helper scripts carried over from the pilot (`analyze_journal_impact.py`, `analyze_journals.py`, `analyze_sensitivity.py`) still compute PDS-excluded variants when run. Those variants were removed from the published `results/` files, because the manuscript reports all-paper results only.

## SCImago data

The second citation database is the SCImago Journal & Country Rank (SJR), 2025 edition, computed from Scopus data. SCImago values are not redistributed in this repository or in the Zenodo deposit (https://doi.org/10.5281/zenodo.24708400). Aggregate statistics computed from them (percentiles, tests, bootstrap intervals in `results/impact_*.csv`, `results/journal_impact_*.csv` and `results/summary.json`) are included, but no journal-level SCImago values.

To obtain the file:

1. Open https://www.scimagojr.com/journalrank.php.
2. Set **Year = 2025**. Keep every other filter at its default (all subject areas, all subject categories, all regions/countries, all types).
3. Click **Download data**. SCImago serves a semicolon-separated CSV (`scimagojr 2025.csv`) with decimal commas.
4. Save it unchanged as `data/scimagojr_2025.csv` (the path is in `.gitignore`).

The export used for the paper had 32,193 records and SHA-256 `55f0e219587c1a056a03d02c3cac52228dcfd0ab4f3fa0ece5f5dfdd4479da2c`. SCImago may revise an edition, so a later download can differ slightly.

Columns used: `Sourceid`, `Title`, `Issn`, `SJR`, `SJR Best Quartile`, `H index` and `Citations / Doc. (2years)`. The paper reports `Citations / Doc. (2years)` as Cites / Doc. (2years), and `SJR` in the supplementary tables.

How the scripts match it (`scripts/analyze_journal_impact.py`, functions `build_scimago_matched` and `load_scimago`):

- Every ISSN in the SCImago `Issn` field (comma-separated, without hyphens, leading zeros sometimes stripped) is normalised to eight characters.
- For each journal in the cached OpenAlex Sources records (`results/openalex_sources.json`), the ISSN-L and all listed ISSNs are normalised the same way and looked up. The first SCImago record found is used.
- Each paper then takes the values of its journal through the OpenAlex ISSN-L. Papers in sources without a match (mostly repositories and book series) have no SCImago value.
- On first run, `load_scimago` builds `results/scimago_2025_matched.csv` from `data/scimagojr_2025.csv` automatically. Journal-level SCImago columns are written to `results/journal_scimago_by_journal.csv`. Both files stay local (`.gitignore`).

If `data/scimagojr_2025.csv` is missing, the scripts that need SCImago values (`analyze_journal_impact.py`, `impact_stats.py`, `analyze_sensitivity.py`) stop with a message explaining these steps. `reproduce_offline.py` completes the OpenAlex-only steps (Figures 1 to 3) and then stops with the same message.

## License

See `LICENSE`.
