# Manual verification of the 3-way author ID (A5100711346)

**Headline counts are unchanged after verification.**

| Quantity | Raw OpenAlex `author.id` | Manually verified |
|---|---:|---:|
| 3-way all authors | 1 | 1 (same person) |
| 3-way last authors | 1 | 1 (same person) |
| 3-way PIs (corresponding, else last) | 0 | 0 |

The single overlapping OpenAlex author ID is [`A5100711346`](https://openalex.org/A5100711346). Every paper in our three samples that carries this ID lists **Yu-Zhong Wang (王玉忠), Sichuan University, College of Chemistry / State Key Laboratory of Polymer Materials Engineering, ORCID [0000-0001-8694-4106](https://orcid.org/0000-0001-8694-4106)** — not a “Wei Yang” homonym and not a different Wang.

## Battery papers (the original doubt)

Crossref author lists and OpenAlex affiliations agree:

1. *Thermotolerant and fireproof gel polymer electrolyte toward high-performance and safe lithium-ion battery*, *Journal of Energy Chemistry*, 2021, DOI [10.1016/j.jechem.2021.05.027](https://doi.org/10.1016/j.jechem.2021.05.027). Authors: Man-Cheng Long; Ting Wang; Ping-Hui Duan; You Gao; Xiu-Li Wang (corr.); Gang Wu (corr.); **Yu-Zhong Wang (last, not corresponding)**. Affiliation: Collaborative Innovation Center for Eco-Friendly and Fire-Safety Polymeric Materials (MoE), National Engineering Laboratory of Eco-Friendly Polymeric Materials (Sichuan), State Key Laboratory of Polymer Materials Engineering, College of Chemistry, Sichuan University, Chengdu 610064, China.

2. *Self-adaptable gel polymer electrolytes enable high-performance and all-round safety lithium ion batteries*, *Energy Storage Materials*, 2022, DOI [10.1016/j.ensm.2022.08.044](https://doi.org/10.1016/j.ensm.2022.08.044). Authors: Man-Cheng Long; Gang Wu (corr.); Xiu-Li Wang (corr.); **Yu-Zhong Wang (last, not corresponding)**. Same Sichuan University affiliation.

Because he is last author but **not** corresponding on these battery papers, he is counted in the 3-way *last-author* and *all-author* overlap, and **not** in the 3-way PI overlap (PI = corresponding if flagged, else last). That is why 3-way PI remains 0.

## All 13 sample papers under A5100711346

All display the name Yu-Zhong Wang, ORCID `0000-0001-8694-4106`, and a Sichuan University affiliation. Frequent co-authors (Shimei Xu, Xuehui Liu, Wenli An, Xiu-Li Wang, Gang Wu) are from the same group.

**Aging (5):**

- 10.1039/d2gc01678h (2022) — last + corresponding
- 10.1021/acssuschemeng.2c00315 (2022) — last
- 10.1016/j.polymdegradstab.2023.110275 (2023) — last + corresponding
- 10.1039/d3gc00864a (2023) — last + corresponding
- 10.1021/acssuschemeng.3c07057 (2024) — last

**Catalytic (6):**

- 10.1016/j.jechem.2021.12.052 (2022) — last + corresponding
- 10.1002/anie.202407510 (2024) — last
- 10.1016/j.progpolymsci.2025.101958 (2025) — last + corresponding
- 10.1002/cssc.202101607 (2021) — last
- 10.1002/anie.202405912 (2024) — last
- 10.1002/anie.202505490 (2025) — last

**Battery (2):** the two papers listed above.

## Profile-level caveat (does not change the counts)

The OpenAlex *author profile* for A5100711346 lists `"Wei Yang"` among `display_name_alternatives` and reports additional `observed_orcids` besides 0000-0001-8694-4106. That is a profile-quality issue. **It does not appear on any of the 13 papers in these samples**: every authorship record uses the name Yu-Zhong Wang and the 0000-0001-8694-4106 ORCID with a Sichuan University affiliation.

## Pairwise PI IDs

All 13 pairwise overlapping PI IDs (6 aging∩catalytic, 4 aging∩battery, 3 catalytic∩battery; Yu-Zhong Wang is in aging∩catalytic only) were checked for name, ORCID and institution consistency across fields. **No name conflicts** (one display name and one ORCID per ID; institutions consistent). Examples of genuine bridges: Haritz Sardón (POLYMAT / UPV-EHU; catalytic upcycling and polycarbonate-to-electrolyte); Shimei Xu and Xuehui Liu (Sichuan University, same group as Wang).

Raw OpenAlex ID counts are therefore also the verified counts for this sample.
