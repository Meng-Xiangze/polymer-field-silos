# One chemistry, three citation economies: Mechanistic commonality, epistemic fragmentation and evaluative asymmetry in polymer degradation research

**Xiangze Meng**

Beijing Scienco Technology Co., Ltd., Beijing, China

ORCID: 0009-0003-3895-4352

Corresponding author: Xiangze Meng, meng_xz@yeah.net

## Abstract

Research evaluation often treats a parent discipline as homogeneous, assuming journal indicators are comparable within it. We test this assumption in polymer degradation research, where three communities, Polymer aging, Chemical recycling and Battery aging, share chain scission, oxidation and hydrolysis chemistry but differ in application framing. We applied one symmetric rule to OpenAlex works published in 2020–2026: a title-and-abstract search followed by a local filter requiring a polymer term, a community-context term and an aging or degradation term. From qualifying pools of 3,791, 5,324 and 93 works we drew seeded random samples of 1,000, 1,000 and all 93. The communities share at most 0.92% of principal investigators. No Battery aging paper cites either other pool, and only 3.4% of Polymer aging and 4.4% of Chemical recycling papers cite the other community's pool. Median two-year journal citedness is 4.8, 7.6 and 8.3, and 0.7%, 11.8% and 26.1% of papers appear in journals scoring at least 15. *Polymer Degradation and Stability* (PDS) sits at the 89th percentile of the Polymer aging distribution. The same percentile corresponds to *Angewandte Chemie International Edition* (16.6) in Chemical recycling and *Advanced Functional Materials* (18.5) in Battery aging. The contrasts with Polymer aging survive journal-level tests, a journal-clustered bootstrap, a second citation database and full-pool checks, whereas the smaller difference between Chemical recycling and Battery aging does not survive clustering. Shared chemistry does not guarantee shared citation networks, and evaluative comparability should not be confused with epistemic integration.

**Keywords:** Research evaluation · Journal impact indicators · Field normalization · Epistemic fragmentation · Citation asymmetry · OpenAlex

## 1 Introduction

Citation-based indicators are only meaningful against a reference set of comparable work. Citation distributions are highly skewed and citation practices differ by field, so raw counts and journal averages cannot be compared across disciplines without normalization (Seglen, 1997; Radicchi et al., 2008; Waltman et al., 2011; Waltman, 2016). The Journal Impact Factor (JIF) was designed to help librarians select journals, not to assess articles or researchers, and its misuse in hiring, promotion and funding is the target of the San Francisco Declaration on Research Assessment (DORA, 2012), the Leiden Manifesto (Hicks et al., 2015) and a substantial critical literature (Larivière & Sugimoto, 2019; McKiernan et al., 2019).

Normalization is usually implemented at the level of a discipline or journal subject category, which assumes that a discipline is internally homogeneous. When it is not, coarse normalization can distort: journal rankings have been shown to penalize interdisciplinary innovation studies relative to business and management (Rafols et al., 2012), and short citation windows disadvantage novel research (Wang et al., 2017). Publication-level classification systems exist because journal categories are too blunt to capture topical structure (Waltman & van Eck, 2012; Ruiz-Castillo & Waltman, 2015).

This study comes from inside one of the communities it observes. Our own research has addressed the mechanisms of polymer photo-oxidative aging, including the crystalline and amorphous phases of polyethylene (Meng et al., 2023a) and the photo-oxidative production of carbon dioxide from poly(butylene adipate-*co*-terephthalate) (Meng et al., 2023b). Our familiarity with the underlying chemistry lets us see that literatures which look separate in bibliographic databases share the same carbon–carbon and carbon–oxygen bond-cleavage and oxidation chemistry, a kinship that purely metadata-based analyses often miss. Working in the Polymer aging community, we noticed that adjacent communities built on this chemistry rarely cite one another and occupy markedly different journal-impact tiers. We therefore stepped back to test those observations systematically with bibliometric statistics across the three communities.

Polymer degradation research draws on a common physicochemical foundation (chain scission, radical oxidation, hydrolysis, crosslinking, and changes in crystallinity, glass transition and segmental mobility) across very different applications. *Polymer aging* studies how plastics, rubbers, coatings and composites lose properties under heat, light, oxygen and moisture. *Chemical recycling* deliberately breaks polymer chains, catalytically or otherwise, to recover monomers or valuable chemicals. *Battery aging* studies how polymer electrolytes, binders and separators degrade during electrochemical cycling. All three fall within broad polymer science or chemistry categories, such as the Clarivate Web of Science *Polymer Science* category or national discipline classifications. When researchers from these subfields compete under a common disciplinary evaluation scheme, journal-indicator disparities can create systematic evaluative bias.

We organize the analysis around three linked concepts. *Mechanistic commonality* denotes shared physicochemical processes, research objects and analytical methods. *Epistemic fragmentation* denotes the separation of communities in authorship, citation and publication venues despite such commonality. *Evaluative asymmetry* denotes systematic differences in how journal-based indicators value the outputs of these communities. We define an application-label premium as a systematic difference in journal-level valuation associated with application framing within a shared disciplinary domain.

Polymer aging and Chemical recycling papers work on nearly the same polymer families, yet they share almost no principal investigators and cite one another only sparsely. We connect work on "invisible colleges" (Zuccala, 2006) and science maps (Leydesdorff & Rafols, 2009; Porter & Rafols, 2009) with the study of journal indicators in evaluation, and address four research questions:

- **RQ1.** To what extent do the three communities share authors and principal investigators, and how broadly and intensely do they cite one another?
- **RQ2.** Do the communities share experimental methods, polymer families and physicochemical processes, and do individual papers study related chemistry under different application labels?
- **RQ3.** How concentrated are the communities in journals, and how far do their journal sets overlap?
- **RQ4.** How large is the journal-impact asymmetry between the communities on a unified citation window, is it robust to the citation database, the clustering of papers within journals and the sampling design, and what does it mean in terms of familiar journal names?

We answer these questions with one retrieval and filtering rule applied identically to the three communities, followed by random sampling, so that each sample describes the typical paper of its community rather than the output of selected journals. Our contribution is threefold. First, we show that shared chemistry coexists with near complete separation in authorship and citation. Second, we measure the journal indicator gap on one citation window and test it against a second database, the clustering of papers within journals and the complete qualifying pools. Third, we translate the gap into journal names through percentile matching, which makes its size legible to the researchers and evaluators who use these journals.

## 2 Data and methods

### 2.1 Symmetric retrieval, local filtering and random sampling

All bibliographic data come from OpenAlex, a fully open index of scholarly works (Priem et al., 2022) whose reference coverage is broadly comparable with proprietary databases (Culbert et al., 2025). The three samples were built with one rule, applied identically to each community, without journal seeding and without citation snowballing (Table S1).

*Retrieval.* For each community we queried the OpenAlex Works API (retrieved 1 December 2026) for articles and reviews in English published in 2020–2026 whose title and abstract match a broad inclusion query. Each query combined three term classes: a polymer-material class (for example polymer, plastic, elastomer, rubber, polyethylene, epoxy, PVC, PET), a community-context class and an aging or degradation class. For Polymer aging, the context and aging classes cover thermal, thermo-oxidative, photo-oxidative, hydrolytic, weathering and service-life aging. For Chemical recycling they cover chemical recycling, depolymerization, solvolysis, glycolysis, hydrogenolysis, pyrolysis, catalytic cracking and upcycling. For Battery aging, the material class is restricted to polymer electrolytes, binders and separators, the context class to battery chemistries, and the aging class to aging, degradation, decomposition, failure and capacity fade. In addition, a Battery aging record must name a polymer battery component in its title (a polymer, gel or solid polymer electrolyte, a binder, a separator or a named polymer such as PEO, PVDF or PAN). The three queries yielded 57,928, 15,730 and 2,509 candidate records after deduplication.

*Local filter.* Because OpenAlex search is stemmed and matches loosely, membership was decided locally on the served title and abstract. A record qualified only if all three classes matched with sufficient salience and no exclusion matched. A term in the title counts twice and each abstract mention once, every class needs a score of at least 2, and the community-defining class (the aging term, the recycling term or the battery-aging term) must appear in the title or at least three times in the abstract. Records without a served abstract qualified only if the title alone matched all three classes. Exclusions remove off-topic uses of the same words (for example metal-alloy aging, cement and asphalt aging, biomedical and agricultural aging, heritage stone, photocatalytic water treatment and microplastic toxicity), and they resolve boundaries between communities: Polymer aging excludes recycling intent, battery and fuel-cell contexts and physical aging, Chemical recycling excludes enzymatic and biological routes, biopolymer-only substrates and battery components, and Battery aging excludes battery recycling, titles on sulfurized polyacrylonitrile (where the polymer is the active material) and capacitor-only devices. Before exclusions, 42 records matched both Polymer aging and Chemical recycling and 6 matched both Polymer aging and Battery aging. After exclusions the three pools are disjoint. Deduplication preceded the local filter, and the filter was applied to the union of the three server sets, so a record retrieved by one query could qualify for another community. This was the case for 21 Chemical recycling and 3 Battery aging works. The complete term lists, exclusions and per-class counts are given in Table S1.

*Deduplication.* Works with the same normalized title and year were merged, keeping the journal version over repository or preprint copies. *Angewandte Chemie* and *Angewandte Chemie International Edition* were treated as one journal, and articles indexed in both editions were counted once. This removed 14, 142 (126 *Angewandte* duplicates) and 7 (6) records.

*Pools and samples.* The qualifying pools contain 3,791 Polymer aging, 5,324 Chemical recycling and 93 Battery aging works. From each of the two larger pools we drew a simple random sample of 1,000 works with a fixed seed (20261201). The Battery aging pool was used in full. For a precision spot-check we drew 30 works at random from each sample (seed 20261202) and graded each on its title and abstract against one criterion, namely whether the work studies aging, degradation, failure or stability in the sense of its community. The check judged 28 (93%), 27 (90%) and 28 (93%) works to be on topic (Table S1).

*Reference journal.* *Polymer Degradation and Stability* (PDS) is the specialist journal of polymer degradation and publishes both Polymer aging and Chemical recycling work. It played no role in retrieval or sampling. It accounts for 197 of 3,791 Polymer aging pool works (5.2%), 63 of 5,324 Chemical recycling pool works (1.2%) and no Battery aging works, and for 51, 12 and 0 sampled papers. Because all PDS papers carry the same journal value, PDS serves as the main anchor for the percentile matching described in Sect. 2.5.

### 2.2 Authors, principal investigators and citation links

Authors were identified by OpenAlex author identifiers. The principal investigator (PI) of a paper was defined as the author(s) flagged as corresponding or, failing that, the last author. Overlap is reported as the intersection count, the percentage of the smaller set and the Jaccard index.

Directed cross-citation was computed from OpenAlex `referenced_works` for each ordered pair of communities (citing → cited). Because the samples are random draws from larger pools, we measure citation from each sample to the complete qualifying pool of the cited community, and report within-sample rates in Table S2. *Citation breadth* is the share of citing papers with at least one reference to the cited pool. *Citation intensity* is the number of such references and their share of all references.

### 2.3 Methods, polymer families and physicochemical processes

We used two transparent regular-expression dictionaries (Table S4): 20 experimental and computational methods (for example FTIR, mechanical testing, electrochemical testing, density functional theory) and 14 research objects, comprising seven polymer material families and seven physicochemical processes and properties. Detection was applied to abstracts reconstructed from the OpenAlex inverted index. Abstracts were available for 770 of 1,000 Polymer aging (77.0%), 695 of 1,000 Chemical recycling (69.5%) and 88 of 93 Battery aging papers (94.6%). All prevalences are therefore *abstract-reported prevalences*. Because the corpus definition also reads abstracts, process terms that overlap the selection classes (oxidation, hydrolysis, depolymerization) partly reflect the definitions, and we interpret them as descriptions of each community's framing rather than independent evidence.

For each pair of communities, we report the cosine similarity and the weighted (Ruzicka) Jaccard similarity of the prevalence vectors, and the set Jaccard index of items present (prevalence of at least 5% or at least three papers), computed separately for all methods, for the 19 methods excluding mechanical testing, for polymer families, for physicochemical processes and for all objects.

### 2.4 Paired chemical case studies

To ground the aggregate similarities in concrete papers, we looked in the qualifying pools for pairs from different communities that name the same polymer and share chemical transformations (partial reaction steps, not necessarily identical complete mechanisms). Each record was verified against Crossref, and the journal value and any direct citation between the two papers were read from OpenAlex (Table S10). The pairs are illustrative, not a random sample.

### 2.5 Journal concentration, unified-window journal citedness and robustness checks

Each work was assigned to its primary-location source. Journal overlap is reported as the Jaccard index of journal sets and the cosine similarity of journal-share distributions. Journal-share displays show the largest journals of each community, whereas all comparisons of journal impact use the full paper-level distributions through medians, percentiles and percentile matching.

Journal impact was measured with the OpenAlex source-level indicator `2yr_mean_citedness`, the citations received in the last complete calendar year by works the source published in the two preceding years, divided by the number of those works. In the 2026 release this is 2025 citations to 2023–2024 works, and the same window is used for every journal (OpenAlex, n.d.). We call it two-year citedness and report it to one decimal place. Values cover 980 of 1,000 Polymer aging, 968 of 1,000 Chemical recycling and 92 of 93 Battery aging papers. As an independent corroboration, we matched the SCImago Journal & Country Rank 2025 edition, computed from Scopus data (González-Pereira et al., 2010; Guerrero-Bote & Moya-Anegón, 2012; SCImago, 2025), and used its "Cites / Doc. (2years)" indicator (902, 894 and 92 papers). Proprietary JIF and CiteScore files are not openly reusable and were not used.

Each paper inherits its journal's value. Because these distributions are skewed and heavily tied, we report only medians and percentiles (P10, P25, P75, P90) together with the shares of papers in journals scoring at least 10 and at least 15, and no means. Differences were tested with two-sided Mann–Whitney *U* tests (Mann & Whitney, 1947) in SciPy (Virtanen et al., 2020). The effect size is the Vargha–Delaney *A* = *U*/(*n*~1~*n*~2~) (Vargha & Delaney, 2000), the probability that a random paper from the first community appears in a higher-citedness journal than one from the second (ties counted as one half).

*Percentile matching.* To translate the gaps into journal names, we located the PDS value inside the Polymer aging distribution. Because all PDS papers share one value, they occupy a tied block from 100 *n*~<~ / *n* to 100 *n*~≤~ / *n*, and we use its midpoint 100 (*n*~<~ + ½ *n*~=~) / *n*. We then read the value at the same percentile in Chemical recycling and Battery aging (linear interpolation) and name the journals nearest to it. We applied the same procedure to two typical general polymer journals that have long been widely recognized in the field, *Polymer* (Elsevier) and *Macromolecules* (American Chemical Society), as further reference anchors.

*Clustering.* Because papers in one journal share its value, paper-level tests overstate precision. We therefore added two checks for both indicators. A journal-level analysis compares the deduplicated journal values of each community with Mann–Whitney tests. A joint journal-clustered bootstrap (seed 42, *B* = 10,000) resamples journals with replacement from the union of all journals, so that each resampled journal carries its paper counts in all three communities at once. It yields percentile 95% confidence intervals (CI) and two-sided bootstrap *p*-values for differences in the paper-weighted median. An independent bootstrap that resamples journals separately within each community gives the same conclusions.

### 2.6 Sensitivity checks

Four checks reuse the frozen data. (i) Full pools: all statistics were recomputed on the complete qualifying pools (3,708, 5,175 and 92 works with a value) instead of the samples. (ii) Abstract availability: papers with and without a served abstract were compared, because some publishers withhold abstracts from OpenAlex and title-only records qualify under a stricter rule. (iii) Boundary: Polymer aging papers whose title or abstract mentions recycling, upcycling, depolymerization, valorization, recovery or related terms (86 of 1,000) were removed. (iv) Reviews were excluded. Results are given in Tables S7–S9.

### 2.7 Reproducibility

The 2,093 sampled works and the 9,208 qualifying pool records were frozen as a snapshot containing authorships, references and reconstructed abstract indices, together with the cached OpenAlex source metadata. The snapshot is deposited at Zenodo (Meng, 2026). SCImago 2025 journal values are publicly available from the SCImago Journal & Country Rank portal and are matched to the OpenAlex journals by ISSN. The scripts at https://github.com/Meng-Xiangze/polymer-field-silos regenerate all statistics, sensitivity tables and Figures 1 to 6 from these files without network calls (Note S1). A generative AI assistant was used to support code development, the robustness analyses, and the drafting and revision of this manuscript. We verified every statistic against the released output files and take full responsibility for the content.

## 3 Results

### 3.1 Fragmented communities and asymmetric citation flows

Author overlap is minimal (Table 1). Of 4,379 Polymer aging, 4,865 Chemical recycling and 623 Battery aging authors, 51, 1 and 3 are shared by the Polymer aging–Chemical recycling, Polymer aging–Battery aging and Chemical recycling–Battery aging pairs, respectively, which is at most 1.16% of the smaller set (Fig. 1b). For PIs, the pairwise overlaps are 10 (0.92%), 0 and 1 (0.69%) (Table S3), and no author or PI appears in all three samples (Fig. 1a).

![Figure 1. Author and citation overlap among the Polymer aging (n = 1,000), Chemical recycling (n = 1,000) and Battery aging (n = 93) samples, 2020–2026. (a) Principal investigators (corresponding author, else last author). (b) All authors. Small overlap regions are marked with leader lines. (c) Papers. The three samples are disjoint by construction. (d) Directed within-sample citation breadth (%), the share of papers in the row (citing) sample that cite at least one paper of the column (cited) sample. The diagonal is within-sample citation coverage. Rates to the complete qualifying pools are given in Table 1](../figures/overlap_summary_en.svg)

Citation between communities is sparse (Table 1). Measured against the complete qualifying pools, 34 of 1,000 Polymer aging papers (3.4%) cite at least one Chemical recycling work, with 59 references (0.15% of all Polymer aging references), and 44 of 1,000 Chemical recycling papers (4.4%) cite at least one Polymer aging work, also with 59 references (0.11%). Breadth is therefore slightly larger from Chemical recycling to Polymer aging, while intensity is slightly larger in the opposite direction. No Battery aging paper cites either other pool, and no Polymer aging or Chemical recycling paper cites the Battery aging pool. Within their own pools, 54.3%, 80.3% and 33.3% of papers cite at least one work. Within the samples alone the cross-community rates fall to 1.1% and 1.4% (Fig. 1d, Table S2).

**Table 1.** Sample size, author overlap and directed cross-citation among the three communities (2020–2026)

| Quantity | Polymer aging | Chemical recycling | Battery aging |
|---|---:|---:|---:|
| Qualifying pool / sample | 3,791 / 1,000 | 5,324 / 1,000 | 93 / 93 |
| Unique authors / PIs | 4,379 / 1,091 | 4,865 / 1,156 | 623 / 144 |
| Papers with a reconstructable abstract | 770 (77.0%) | 695 (69.5%) | 88 (94.6%) |
| Median references per paper | 36 | 48 | 51 |
| Cites Polymer aging pool | 54.3% (543) | 4.4% (44) | 0.0% (0) |
| Cites Chemical recycling pool | 3.4% (34) | 80.3% (803) | 0.0% (0) |
| Cites Battery aging pool | 0.0% (0) | 0.0% (0) | 33.3% (31) |

| Pair | Shared papers | Shared authors (% of smaller; Jaccard) | Shared PIs (% of smaller; Jaccard) |
|---|---:|---:|---:|
| Polymer aging ∩ Chemical recycling | 0 | 51 (1.16%; 0.0055) | 10 (0.92%; 0.0045) |
| Polymer aging ∩ Battery aging | 0 | 1 (0.16%; 0.0002) | 0 (0.00%; 0.0000) |
| Chemical recycling ∩ Battery aging | 0 | 3 (0.48%; 0.0005) | 1 (0.69%; 0.0008) |
| All three | 0 | 0 | 0 |

*Note.* In the three citation rows, each cell is the share (count) of papers in the column (citing) sample that cite at least one work of the named (cited) qualifying pool. Diagonal cells are citation coverage of the community's own pool. PI = corresponding author(s), else last author. Citation intensity and within-sample rates are given in Table S2.

### 3.2 Shared polymers, divergent problem definitions

Social fragmentation is not matched by methodological separation (Fig. 2). The method-prevalence vectors of Polymer aging and Chemical recycling have a cosine similarity of 0.857, and 18 of the 19 methods present in either community are present in both. Mechanical testing, reported in 43.4% of Polymer aging and 10.6% of Chemical recycling abstracts, contributes 55.6% of their method dot product, but without it the cosine remains 0.805. Battery aging is dominated by electrochemical characterization (69.3% of abstracts, against 1.4% in Polymer aging and 3.5% in Chemical recycling). Its method cosine is 0.210 with Polymer aging and 0.374 with Chemical recycling.

![Figure 2. Method and research-object profiles from reconstructed OpenAlex abstracts, contrasted with social overlap. (a) Pairwise method cosine, object cosine, PI overlap (% of the smaller set) and within-sample cross-citation rate (average of both directions). (b) Abstract-reported prevalence (%) of experimental and computational methods. (c) Abstract-reported prevalence (%) of polymer families and physicochemical processes. Denominators are papers with a non-empty abstract (Polymer aging 770, Chemical recycling 695, Battery aging 88). Regular-expression dictionaries are listed in Table S4](../figures/method_object_overlap_en.svg)

Decomposing the research objects sharpens the picture (Table S4c). Polymer aging and Chemical recycling work on largely the same materials: six of the seven polymer families are present in both, and the prevalence cosine is 0.822. Their physicochemical processes diverge more (cosine 0.451). Oxidation and radicals appear in 22.1% of Polymer aging abstracts against 2.2% of Chemical recycling abstracts, hydrolysis and depolymerization in 31.2% of Chemical recycling abstracts against 4.2% of Polymer aging abstracts, and interfaces in 58.0% of Battery aging abstracts. Polyolefins (24.5% and 44.3%) and polyesters (9.9% and 34.2%) are the shared materials of the first two communities, whereas polyethers and fluoropolymers characterize Battery aging. The communities thus share materials and many concepts while assigning different mechanistic priorities to them.

### 3.3 Shared chemistry, different labels: paired case studies

Table 2 illustrates this at the level of individual papers. In each of three pairs drawn from the qualifying pools, two papers study the same polymer and share chemical transformations (partial reaction steps rather than identical complete mechanisms) but carry different application framing. None of the later papers cites its earlier counterpart. Journal values differ in every pair, and in all three the Polymer aging paper appears in the journal with the lower value.

**Table 2.** Paired chemical case studies from the qualifying pools: same polymer, shared chemical transformations, different application framing, citation link and journal two-year citedness

| Case: polymer and shared chemistry | Polymer aging paper: framing; source (2-yr citedness) | Chemical recycling or Battery aging paper: framing; source (2-yr citedness) | Direct citation between the pair |
|---|---|---|---|
| 1. Epoxy–amine networks: shared oxidative C–N/C–C bond cleavage at amine cross-links (full pathways differ) | Service-life oxidation of epoxy–amine coatings; Morsch et al. (2020), *Polym. Degrad. Stab.* (8.7) | Catalytic oxidative chemical recycling of epoxy; Liu et al. (2024), *Angew. Chem. Int. Ed.* (16.6) [Chemical recycling] | None |
| 2. PET: shared ester-bond hydrolysis (long-term hydrolytic aging vs. catalyst-free alkaline hydrolysis) | Long-term hydrolytic aging and lifetime of PET; Arhant et al. (2023), *Polym. Degrad. Stab.* (8.7) | Closed-loop recycling of PET waste by alkaline hydrolysis; Üǧdüler et al. (2020), *Green Chem.* (10.7) [Chemical recycling] | None |
| 3. PEO/PEG: related polyether oxidation (bulk H~2~O~2~ oxidation of PEG vs. interfacial oxidation products observed by XPS) | Oxidative degradation of PEG; Payne et al. (2021), *Polym. Degrad. Stab.* (8.7) | Stability and failure of PEO-based solid-state cells with high-voltage cathodes; Yusim et al. (2023), *Angew. Chem. Int. Ed.* (16.6) [Battery aging] | None |

*Note.* Pairs were identified in the qualifying pools. Framing paraphrases the title and abstract, and 2-yr citedness is the OpenAlex `2yr_mean_citedness` of the journal. Direct citation is read from OpenAlex `referenced_works` in both directions. DOIs, author lists and Crossref verification are given in Table S10.

Two papers on FeCl~3~-mediated, light-driven aerobic oxidation of polystyrene to benzoic acid show how the rule handles the boundary between Polymer aging and Chemical recycling. One is titled as chemical upcycling (Oh & Stache, 2022) and qualifies for Chemical recycling. The other is titled as oxidative degradation (Zhang et al., 2024) and would be assigned to Polymer aging on its title alone. Its abstract states a recycling purpose, so the recycling-intent exclusion removes it from Polymer aging, and it does not reach the salience threshold of the Chemical recycling context class. Community membership thus follows the stated purpose of a work rather than its title wording, and borderline records of this kind are left out rather than assigned to the wrong community.

### 3.4 Journal ecosystems

The Polymer aging sample is spread over 415 sources, the Chemical recycling sample over 376 and the Battery aging sample over 50, and 16 sources are shared by all three. The largest Polymer aging journals are *Polymers* (8.6%), PDS (5.1%), *Polymer Composites* and *Journal of Applied Polymer Science* (3.1% each). The largest Chemical recycling journals are *ACS Sustainable Chemistry & Engineering* (4.6%), *Chemical Engineering Journal* (3.2%), *Journal of Analytical and Applied Pyrolysis* (3.1%) and *Angewandte Chemie International Edition* (2.7%), followed by *Journal of Environmental Chemical Engineering* (2.4%), *Green Chemistry* and *Fuel* (2.0% each). Battery aging is concentrated in *ACS Applied Energy Materials* (8.6%), *Advanced Functional Materials* and *Angewandte Chemie International Edition* (7.5% each). PDS publishes 1.2% of the Chemical recycling sample and no Battery aging paper.

![Figure 3. Journal shares and journal-set overlap. (a) Union of the eight largest journals of each community by paper count (22 journals, ties at the eighth rank resolved by record order), sorted by OpenAlex two-year citedness (in parentheses, highest at the top). These 22 journals cover 28.1% of the Polymer aging sample, 26.3% of the Chemical recycling sample and 46.2% of the Battery aging sample, so the panel shows the journal cores, not the full distributions, which are compared in Figs. 4 and 5. Cells give the percentage of the community's sample (· = less than 1%), and journal names follow standard abbreviations. (b) Pairwise Jaccard index of journal sets and cosine similarity of journal-share distributions. *Polymer Degradation and Stability* (PDS) accounts for 51 of 1,000 Polymer aging papers, 12 of 1,000 Chemical recycling papers and no Battery aging papers](../figures/journal_overlap_en.svg){width=15.7cm}

Figure 3a shows the eight largest journals of each community, which together cover 26.1%, 21.9% and 43.0% of the three samples. Sorted by two-year citedness, the list shows a clear gradient. Five of the eight largest Battery aging journals score above 9, six of the eight largest Chemical recycling journals lie between 7.6 and 13.1, and seven of the eight largest Polymer aging journals score below 7.5, with PDS (8.7) the highest Polymer aging journal. The exceptions in Battery aging are *ACS Applied Energy Materials* (5.7), its largest journal, and *Journal of The Electrochemical Society* (3.9). Journal share cosine is 0.289 between Polymer aging and Chemical recycling, 0.085 between Polymer aging and Battery aging and 0.249 between Chemical recycling and Battery aging (Fig. 3b, Table S5). PDS carries 5.1% of the Polymer aging sample but only 1.2% of the Chemical recycling sample, so it links the two communities weakly, and beyond it the communities publish largely in different journals.

### 3.5 Application-associated stratification of journal impact

On the unified OpenAlex two-year window, median journal citedness increases across the three communities, from 4.8 for Polymer aging to 7.6 for Chemical recycling and 8.3 for Battery aging papers (Table 3, Fig. 4a). The interquartile ranges are 2.9–7.3, 4.6–10.7 and 5.5–16.6, and the 90th percentiles are 8.7, 16.6 and 18.5. Shares in journals scoring at least 10 are 5.4%, 27.1% and 39.1%, and the shares at a threshold of 15 are 0.7%, 11.8% and 26.1% (Fig. 4b). All paper-level pairwise differences are significant (Polymer aging versus Chemical recycling: *U* = 293,013.5, *p* = 2.5 × 10^−48^, *A* = 0.309. Polymer aging versus Battery aging: *U* = 22,814.5, *p* = 4.3 × 10^−15^, *A* = 0.253. Chemical recycling versus Battery aging: *U* = 38,053.0, *p* = 0.021, *A* = 0.427).

![Figure 4. Paper-level journal two-year citedness. (a) OpenAlex two-year citedness of the publishing journal (unified window: 2025 citations to 2023–2024 works) for every paper, shown as jittered points, a violin (kernel density of values within 1.5 interquartile ranges of the box) and a box from P25 to P75 with the median line and whiskers to 1.5 interquartile ranges. The y-axis is broken at 30. The lower segment (0–30) and the upper segment (30–60) are both linear, and the upper segment uses a compressed scale. The dashed line marks *Polymer Degradation and Stability* (PDS, 8.7), the dash-dotted line *Macromolecules* (5.9) and the dotted line the threshold of 15. Brackets give paper-level two-sided Mann–Whitney tests (\*\*\* *p* < 0.001, \* *p* < 0.05). Polymer aging versus Chemical recycling *p* = 2.5 × 10^−48^, Polymer aging versus Battery aging *p* = 4.3 × 10^−15^, Chemical recycling versus Battery aging *p* = 0.021. (b) Share of papers by two-year citedness band, with the shares at or above 10 and 15 printed above each bar. Coverage: Polymer aging 980/1,000, Chemical recycling 968/1,000, Battery aging 92/93](../figures/journal_impact_en.svg){width=15.8cm}

Percentile matching gives these contrasts a journal-name reading (Figs. 5 and 6, Table S6e and S6f). All 51 PDS papers in the Polymer aging sample share the value 8.7 and occupy the 86.7th to 91.9th percentiles, with midpoint 89.3. At the same percentile, the Chemical recycling distribution reaches 16.6, the value of *Angewandte Chemie International Edition* (27 papers), *Journal of Energy Chemistry* (16.6) and *Accounts of Chemical Research* (16.7), and the Battery aging distribution reaches 18.5, the value of *Advanced Functional Materials* (7 papers), followed by *Carbon Energy* (17.2). Read in the other direction, the PDS value sits at the 64.5th percentile of Chemical recycling and the 52.2nd percentile of Battery aging. A journal that ranks near the top of Polymer aging is therefore an average venue in Battery aging.

![Figure 5. Percentile matching. Empirical percentile curves of paper-level OpenAlex two-year citedness in the three communities. The dashed line marks the midpoint percentile of *Polymer Degradation and Stability* (PDS) in Polymer aging (89.3). Markers show the value at that percentile in each community, labelled with the journal at that value: PDS (8.7) in Polymer aging, *Angewandte Chemie International Edition* (16.6) in Chemical recycling and *Advanced Functional Materials* (18.5) in Battery aging](../figures/journal_anchors_en.svg){width=11.5cm}

Two typical general polymer journals that have long been widely recognized in the field, *Polymer* (Elsevier) and *Macromolecules* (American Chemical Society), give the same reading (Fig. 6b and 6c, Table S6f and S6g). *Polymer* (5.0) spans percentiles 51.9 to 53.6 of Polymer aging (midpoint 52.8), close to the community median. At that percentile Chemical recycling reaches 7.6, the value of *Journal of Analytical and Applied Pyrolysis*, and Battery aging reaches 8.9, the value of *Nano Research*. *Macromolecules* (5.9) sits at the 62.1st percentile of Polymer aging. The same percentile corresponds to *Journal of Environmental Chemical Engineering* (8.5) in Chemical recycling and to an interpolated 10.6 in Battery aging, where the nearest journal is *Small* (10.9). Read in the other direction, *Macromolecules* sits at the 36.5th percentile of Chemical recycling and the 39.1st of Battery aging. A general polymer journal that places above the median of Polymer aging thus places below the median of both application-framed communities. These positions describe where journals fall within each distribution. They do not rank journals by quality, and a higher value is not necessarily better even within one community.

![Figure 6. Percentile matching as journal cards. Each schematic card names a journal and its publisher, the seal gives the OpenAlex two-year citedness of the journal, and the line below gives the community and the percentile at which the value is read in its paper-level distribution. Cards are schematic and do not reproduce journal covers. Each row starts from a reference journal in Polymer aging and maps its midpoint percentile to the other two communities. (a) PDS (8.7) spans percentiles 86.7–91.9 (midpoint 89.3), which corresponds to *Angewandte Chemie International Edition* (16.6) in Chemical recycling and *Advanced Functional Materials* (18.5) in Battery aging. (b) *Polymer* (5.0) spans percentiles 51.9–53.6 (midpoint 52.8), which corresponds to *Journal of Analytical and Applied Pyrolysis* (7.6) and *Nano Research* (8.9). (c) *Macromolecules* (5.9) spans percentiles 61.9–62.2 (midpoint 62.1), which corresponds to *Journal of Environmental Chemical Engineering* (8.5) in Chemical recycling and to *Small* (10.9) in Battery aging, the journal nearest to the interpolated value 10.6. *Polymer* and *Macromolecules* are typical general polymer journals that have long been widely recognized in the field and serve as further reference anchors](../figures/journal_cards_en.svg){width=15.8cm}

**Table 3.** Paper-level distribution of journal two-year citedness (OpenAlex: 2025 citations to 2023–2024 works), SCImago 2025 corroboration and robustness checks

| Indicator | Community | *n* (valid / total) | P10 | P25 | Median | P75 | P90 | ≥10 (%) | ≥15 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenAlex | Polymer aging | 980 / 1,000 | 0.8 | 2.9 | 4.8 | 7.3 | 8.7 | 5.4 | 0.7 |
| OpenAlex | Chemical recycling | 968 / 1,000 | 2.3 | 4.6 | 7.6 | 10.7 | 16.6 | 27.1 | 11.8 |
| OpenAlex | Battery aging | 92 / 93 | 3.6 | 5.5 | 8.3 | 16.6 | 18.5 | 39.1 | 26.1 |
| SCImago | Polymer aging | 902 / 1,000 | 1.6 | 3.2 | 4.8 | 6.1 | 8.5 | 4.7 | 1.3 |
| SCImago | Chemical recycling | 894 / 1,000 | 3.5 | 4.9 | 7.2 | 10.4 | 16.1 | 27.3 | 12.4 |
| SCImago | Battery aging | 92 / 93 | 3.0 | 5.1 | 7.7 | 16.5 | 20.0 | 38.0 | 26.1 |

| Comparison | OpenAlex: *U* (*p*; *A*) | SCImago: *U* (*p*) |
|---|---:|---:|
| Polymer aging vs Chemical recycling | 293,013.5 (2.5 × 10^−48^; 0.309) | 231,748.0 (6.8 × 10^−55^) |
| Polymer aging vs Battery aging | 22,814.5 (4.3 × 10^−15^; 0.253) | 23,479.0 (6.4 × 10^−12^) |
| Chemical recycling vs Battery aging | 38,053.0 (0.021; 0.427) | 37,164.0 (0.13) |

| Comparison | Journal-level *p* (*A*) | Joint bootstrap median difference [95% CI] (*p*~boot~) |
|---|---:|---:|
| Polymer aging vs Chemical recycling | 2.7 × 10^−7^ (0.392) | −2.8 [−4.0, −1.2] (0.0026) |
| Polymer aging vs Battery aging | 2.5 × 10^−9^ (0.239) | −3.5 [−8.8, −0.5] (0.0100) |
| Chemical recycling vs Battery aging | 1.1 × 10^−3^ (0.356) | −0.7 [−5.8, 2.0] (0.54) |

*Note.* Values are reported to one decimal place, and unrounded values are in the deposited CSVs. SCImago = SCImago Journal & Country Rank 2025, "Cites / Doc. (2years)". Two-sided Mann–Whitney *U* tests, where *U* and *A* refer to the first-named community. Missing values are sources without an OpenAlex value or without a SCImago match (mostly repositories and book series). The lower panel gives the journal-level (deduplicated) Mann–Whitney tests, with *A* the Vargha–Delaney effect size, and the joint journal-clustered bootstrap of the paper-weighted median difference (first-named minus second-named community, seed 42, *B* = 10,000). Complete statistics are given in Table S6.

The robustness checks confirm the contrasts with Polymer aging (Table 3, Table S6). Journal-level medians are lower but keep the same order (3.5, 4.9 and 7.3 for 401, 360 and 49 journals), and all three OpenAlex journal-level contrasts are significant. In the joint journal-clustered bootstrap, the median differences between Polymer aging and each of the other two communities exclude zero with both OpenAlex and SCImago. The contrast between Chemical recycling and Battery aging is less robust. It is significant at paper level (*p* = 0.021, *A* = 0.427) and at journal level with OpenAlex (*p* = 1.1 × 10^−3^), but its bootstrap interval includes zero (−0.7 [−5.8, 2.0]), and SCImago shows no significant difference at paper or journal level (*p* = 0.13 and 0.084). The two communities differ mainly in the upper tail, where 26.1% of Battery aging and 11.8% of Chemical recycling papers appear in journals scoring at least 15, and much less at the median (8.3 versus 7.6).

### 3.6 Sensitivity to sampling design

The main contrasts do not depend on the sample draw (Tables S7–S9). In the complete qualifying pools the medians are 4.9, 7.4 and 8.3, the shares at or above 15 are 0.4%, 10.9% and 26.1%, both contrasts with Polymer aging give *p* < 0.001 (Polymer aging versus Chemical recycling *A* = 0.328), and Chemical recycling versus Battery aging gives *p* = 0.008. Removing the 86 Polymer aging papers that mention recycling-related terms leaves the Polymer aging median at 4.8 and both contrasts unchanged (*p* = 4.5 × 10^−48^ and 2.7 × 10^−15^), while it removes 3 of the 11 Polymer aging papers that cite the Chemical recycling sample. Excluding reviews (8, 28 and 1 papers) leaves the medians at 4.8, 7.6 and 8.3.

Abstract availability is uneven. Papers without a served abstract appear in higher-citedness journals (medians 6.7 and 8.8 for Polymer aging and Chemical recycling, against 4.2 and 6.4 with an abstract), and PDS accounts for 15.5% of Polymer aging papers without an abstract but only 2.1% of those with one, consistent with publishers that withhold abstracts from OpenAlex. Restricting all three communities to papers with an abstract leaves every contrast significant (Polymer aging versus Chemical recycling *p* = 5.7 × 10^−28^, *A* = 0.332. Polymer aging versus Battery aging *p* = 1.7 × 10^−17^. Chemical recycling versus Battery aging *p* = 3.9 × 10^−4^).

## 4 Discussion

### 4.1 Material commonality, process divergence and epistemic fragmentation

Commonality is strongest where it is least specific: in the materials studied and in generic tools such as mechanical testing. It is weakest in the physicochemical processes that define a problem, which follow the application: oxidation for service life, hydrolysis and depolymerization for recovery, interfaces for electrochemical stability. The deeper question is therefore not why distant fields fail to talk, but why communities working on nearly identical polymer families develop such divergent problem definitions, mechanistic priorities and citation economies. The paired cases answer part of it. Shared transformations, such as oxidative cleavage of epoxy–amine networks or ester hydrolysis of PET, are a degradation problem in one framing and a synthetic route in the other, and each framing brings its own literature, journals and evaluative currency. Boundaries between application communities need not coincide with boundaries of scientific knowledge.

A second lesson concerns sampling design. Corpora seeded with selected journals or expanded through citation links tend to over-represent the venues and authors that connect communities, and can make a community look closer to its neighbours than its typical paper is. A symmetric rule with random sampling describes the typical paper of each community, and on that basis both the separation in authorship and citation and the gap in journal citedness are large.

### 4.2 Application-label premiums in research evaluation

The findings point to an application-label premium. Within one parent discipline, polymer degradation studies framed in terms of circular chemistry or energy storage are associated with journals whose median two-year citedness is substantially higher than that of Polymer aging work (7.6 and 8.3 versus 4.8), and the gap widens in the upper tail, where 11.8% and 26.1% of papers reach journals scoring at least 15, against 0.7% of Polymer aging papers. Shared materials and overlapping chemical transformations thus coexist with large journal-indicator gaps.

The premium is a property of journals, not of individual papers, and should not be read as a difference in scientific quality. Journal indicators reflect the size, citation density and growth of the communities they serve (Seglen, 1997; Larivière & Sugimoto, 2019). In this corpus, Chemical recycling and Battery aging papers carry a median of 48 and 51 OpenAlex references, against 36 for Polymer aging papers. This is the classic between-field problem of citation analysis (Radicchi et al., 2008; Waltman, 2016), reproduced *inside* a domain that broad subject categories treat as one. Where discipline-level journal metrics serve as evaluative thresholds, this structural difference can become an incentive: the application label, rather than the mechanistic contribution, can come to define productivity.

These two patterns can be read as a mutually reinforcing coupling. Because Chemical recycling and Battery aging papers carry longer reference lists, and almost none of those references point into the Polymer aging pool (none from Battery aging, and 0.11% of Chemical recycling references), that citation volume remains inside each community's own journal pool. The resulting concentration can raise the two-year citedness of those journals, while the Polymer aging pool receives almost none of that citation surplus. Once an application label has a self-contained high-citedness journal ecosystem, authors targeting those venues have every reason to address that ecosystem's readers and prior literature rather than the lower-citedness Polymer aging literature, which can further thin cross-community citation. We present this loop as a theoretically grounded interpretation of the 2020–2026 cross-sectional pattern, not as a demonstrated causal sequence, because the data cannot establish which side of the coupling came first.

### 4.3 Distinct dimensions of novelty and the epistemic costs of silos

The cases also show that a single journal-level metric conflates three dimensions of novelty. *Application novelty* places known chemistry in a new context. *Mechanistic novelty* advances understanding of how bonds break, radicals propagate or interfaces evolve. *Methodological novelty* creates new ways to observe or model these processes. Changing the application context can create substantial practical value, such as a route from waste epoxy to recovered monomers, without necessarily advancing the underlying mechanism, which the Polymer aging literature may already describe. Evaluation should recognize the three dimensions separately rather than subsume them under one journal-level number (cf. Wang et al., 2017).

If evaluation rewards application labels while communities remain fragmented, three epistemic costs can be expected. They are theoretically grounded hypotheses, not effects demonstrated by these cross-sectional data. First, degradation pathways characterized in one community may be rediscovered in another. The absence of Battery aging citations to the Polymer aging pool makes this plausible for polymer electrolytes and binders. Second, mature tools such as lifetime-prediction kinetics, accelerated-aging protocols and stabilization strategies travel only if they are read. Third, if students, grants and positions follow journal metrics, effort may shift away from the mechanistic core on which all three communities depend. Specialization is productive when it deepens knowledge, but costly when it blocks circulation across related problems. These costs and the coupling described in Sect. 4.2 can reinforce one another. Communities with high journal values have little reason to engage with the mechanistic literature, while the community that produces it is dispersed and valued least. Testing this loop requires longitudinal, content-level and survey data.

### 4.4 Evaluative comparability versus epistemic integration

Two policy goals should be kept apart. The first is *evaluative comparability*: a Polymer aging paper should be compared with other Polymer aging papers, not with Battery aging papers. Publication-level classifications (Waltman & van Eck, 2012; Ruiz-Castillo & Waltman, 2015), percentile indicators (Bornmann & Marx, 2014, 2015) and journal-independent, article-level assessment, as recommended by DORA (2012) and the Leiden Manifesto (Hicks et al., 2015), serve this goal. Journal impact is still widely used in review, promotion and tenure (McKiernan et al., 2019). There is, however, a reflexive tension. Topic-level normalization built on citation networks would detect the clusters documented here and normalize within them. It would solve comparability while risking locking in the silos, because a field defined by who cites whom inherits the fragmentation it measures.

The second goal is *epistemic integration*, which normalization cannot deliver. It requires mechanism-based taxonomies that cut across applications (for example, radical oxidation of polyolefins and polyethers or ester hydrolysis, irrespective of whether the result is failure or feedstock), shared experimental benchmarks such as common accelerated-aging and degradation-kinetics protocols, cross-community reviews, and funding calls that reward collaboration across application labels. Scientific knowledge should be cumulative across applications, not merely within them.

### 4.5 Limitations

First, the pools are defined by vocabulary. Even with three term classes, salience weighting and exclusions, a spot-check judged 90–93% of qualifying works to be on topic, and records without a served abstract qualify only on a title match, which under-represents publishers that withhold abstracts. PDS in particular is probably under-represented in the Polymer aging pool for this reason, and the abstract-availability check (Sect. 3.6) bounds the effect. Second, the Battery aging pool is small (93 works), because it requires a polymer component named in the title, a battery context and an explicit aging term at once. Because the title must name a polymer component, the pool favours papers whose main subject is the polymer electrolyte, binder or separator, and it may under-represent cell-level studies that report polymer degradation only in the abstract. Its estimates are less precise, and its contrast with Chemical recycling is not significant in the clustered bootstrap or with SCImago. Third, method and object profiles describe abstract-available subsets, and process terms that overlap the selection classes partly reflect the definitions. Dictionary matches indicate proximity of methods and objects, not identity of mechanisms, and the case studies are illustrative. Fourth, journal indicators describe journals, not articles, so paper-level tests overstate precision, which the journal-level and clustered checks address. Fifth, both indicators are open proxies whose denominators differ from the JIF's citable items, and every paper inherits its journal's 2025 value regardless of its own publication year between 2020 and 2026. Sixth, cross-citation is measured against the qualifying pools, not the whole literature, and OpenAlex reference coverage is incomplete for some sources (Culbert et al., 2025). The low rates are reported as citation separation between the defined communities, not as evidence that knowledge is not inherited across the field. Finally, the analysis covers three communities in one discipline over a seven-year window, and the 2026 volume is incomplete because records were retrieved on 1 December 2026. Whether similar premiums occur elsewhere remains to be tested.

## 5 Conclusions

Polymer aging, Chemical recycling and Battery aging study the degradation of the same polymer families, yet they share almost no authors, cite one another only sparsely, and occupy journal ecosystems whose median two-year citedness rises from 4.8 to 7.6 and 8.3. Only 0.7% of Polymer aging papers appear in journals scoring at least 15, against 11.8% of Chemical recycling and 26.1% of Battery aging papers. A journal at the 89th percentile of Polymer aging corresponds to *Angewandte Chemie International Edition* in Chemical recycling and *Advanced Functional Materials* in Battery aging. Even *Macromolecules*, which places above the Polymer aging median, falls below the median of both other communities. The contrasts with Polymer aging survive journal-level, journal-clustered, full-pool and abstract-availability checks, whereas the difference between Chemical recycling and Battery aging lies mainly in the upper tail and does not survive clustering. The chemistry is shared, but the citation economies are not. Correcting the misalignment requires comparable evaluation within topics and deliberate integration across them, and these are not the same goal.

## Statements and Declarations

**Funding.** This study was conducted independently by the author without external funding. No funds, grants, or other support were received.

**Competing interests.** The author declares no competing financial or non-financial interests. The author's employment affiliation (Beijing Scienco Technology Co., Ltd.) is unrelated to the polymer degradation scientometric analysis and had no role in study design, data analysis, or manuscript preparation.

**Ethics approval and consent.** Not applicable. The study analyses publicly available bibliographic metadata and involves no human participants or animals.

**Data availability.** The frozen OpenAlex snapshot (2,093 sampled works and 9,208 qualifying pool records), the deduplicated candidate records and the cached OpenAlex source metadata are deposited at Zenodo (Meng, 2026, https://doi.org/10.5281/zenodo.24708400). The retrieval queries, the local filter and all derived result tables are openly available at https://github.com/Meng-Xiangze/polymer-field-silos. SCImago Journal & Country Rank 2025 data are publicly available at https://www.scimagojr.com and are not redistributed. We matched them to the OpenAlex journals by ISSN as described in Note S1. OpenAlex data are released under the CC0 licence.

**Code availability.** All analysis code (Python 3.11+), including the offline reproduction script `scripts/reproduce_offline.py`, is available at https://github.com/Meng-Xiangze/polymer-field-silos.

**Author contributions.** Xiangze Meng: Conceptualization, Methodology, Data curation, Formal analysis and investigation, Visualization, Writing (original draft preparation), Writing (review and editing).

## References

Arhant, M., Le Gall, M., & Le Gac, P.-Y. (2023). Non-Arrhenian hydrolysis of polyethylene terephthalate – A 5-year long aging study above and below the glass transition temperature. *Polymer Degradation and Stability, 215*, 110439. https://doi.org/10.1016/j.polymdegradstab.2023.110439

Bornmann, L., & Marx, W. (2014). How to evaluate individual researchers working in the natural and life sciences meaningfully? A proposal of methods based on percentiles of citations. *Scientometrics, 98*(1), 487–509. https://doi.org/10.1007/s11192-013-1161-y

Bornmann, L., & Marx, W. (2015). Methods for the generation of normalized citation impact scores in bibliometrics: Which method best reflects the judgements of experts? *Journal of Informetrics, 9*(2), 408–418. https://doi.org/10.1016/j.joi.2015.01.006

Culbert, J. H., Hobert, A., Jahn, N., Haupka, N., Schmidt, M., Donner, P., & Mayr, P. (2025). Reference coverage analysis of OpenAlex compared to Web of Science and Scopus. *Scientometrics, 130*(4), 2475–2492. https://doi.org/10.1007/s11192-025-05293-3

DORA. (2012). *San Francisco Declaration on Research Assessment*. Retrieved November 30, 2026, from https://sfdora.org/read/

González-Pereira, B., Guerrero-Bote, V. P., & Moya-Anegón, F. (2010). A new approach to the metric of journals' scientific prestige: The SJR indicator. *Journal of Informetrics, 4*(3), 379–391. https://doi.org/10.1016/j.joi.2010.03.002

Guerrero-Bote, V. P., & Moya-Anegón, F. (2012). A further step forward in measuring journals' scientific prestige: The SJR2 indicator. *Journal of Informetrics, 6*(4), 674–688. https://doi.org/10.1016/j.joi.2012.07.001

Hicks, D., Wouters, P., Waltman, L., de Rijcke, S., & Rafols, I. (2015). Bibliometrics: The Leiden Manifesto for research metrics. *Nature, 520*(7548), 429–431. https://doi.org/10.1038/520429a

Larivière, V., & Sugimoto, C. R. (2019). The journal impact factor: A brief history, critique, and discussion of adverse effects. In W. Glänzel, H. F. Moed, U. Schmoch, & M. Thelwall (Eds.), *Springer handbook of science and technology indicators* (pp. 3–24). Springer. https://doi.org/10.1007/978-3-030-02511-3_1

Leydesdorff, L., & Rafols, I. (2009). A global map of science based on the ISI subject categories. *Journal of the American Society for Information Science and Technology, 60*(2), 348–362. https://doi.org/10.1002/asi.20967

Liu, L., Liu, X., Li, X., Xu, S., & Wang, Y.-Z. (2024). An integrative chemical recycling approach for catalytic oxidation of epoxy resin and in situ separation of degraded products. *Angewandte Chemie International Edition, 63*(26), e202405912. https://doi.org/10.1002/anie.202405912

Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *The Annals of Mathematical Statistics, 18*(1), 50–60. https://doi.org/10.1214/aoms/1177730491

McKiernan, E. C., Schimanski, L. A., Muñoz Nieves, C., Matthias, L., Niles, M. T., & Alperin, J. P. (2019). Use of the Journal Impact Factor in academic review, promotion, and tenure evaluations. *eLife, 8*, e47338. https://doi.org/10.7554/eLife.47338

Meng, X. (2026). *Frozen OpenAlex snapshot for "One chemistry, three citation economies: Mechanistic commonality, epistemic fragmentation and evaluative asymmetry in polymer degradation research"* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24708400

Meng, X., Jin, G., & Yang, R. (2023a). A quantum chemical and molecular dynamics simulation study on photo-oxidative aging of polyethylene: Mechanism and differences between crystalline and amorphous phases. *Polymer Degradation and Stability, 217*, 110536. https://doi.org/10.1016/j.polymdegradstab.2023.110536

Meng, X., Ye, Y., & Yang, R. (2023b). Computational and experimental study on the mechanism of CO~2~ production during photo-oxidative degradation of poly(butylene adipate-*co*-terephthalate): Differences between PBA and PBT segments. *Macromolecules, 56*(19), 7749–7762. https://doi.org/10.1021/acs.macromol.3c01649

Morsch, S., Liu, Y., Lyon, S. B., Gibbon, S. R., Gabriele, B., Malanin, M., & Eichhorn, K.-J. (2020). Examining the early stages of thermal oxidative degradation in epoxy-amine resins. *Polymer Degradation and Stability, 176*, 109147. https://doi.org/10.1016/j.polymdegradstab.2020.109147

Oh, S., & Stache, E. E. (2022). Chemical upcycling of commercial polystyrene via catalyst-controlled photooxidation. *Journal of the American Chemical Society, 144*(13), 5745–5749. https://doi.org/10.1021/jacs.2c01411

OpenAlex. (n.d.). *Source object*. OpenAlex technical documentation. Retrieved November 30, 2026, from https://docs.openalex.org/api-entities/sources/source-object

Payne, M. E., Kareem, O. O., Williams-Pavlantos, K., Wesdemiotis, C., & Grayson, S. M. (2021). Mass spectrometry investigation into the oxidative degradation of poly(ethylene glycol). *Polymer Degradation and Stability, 183*, 109388. https://doi.org/10.1016/j.polymdegradstab.2020.109388

Porter, A. L., & Rafols, I. (2009). Is science becoming more interdisciplinary? Measuring and mapping six research fields over time. *Scientometrics, 81*(3), 719–745. https://doi.org/10.1007/s11192-008-2197-2

Priem, J., Piwowar, H., & Orr, R. (2022). *OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts* (arXiv:2205.01833). arXiv. https://doi.org/10.48550/arXiv.2205.01833

Radicchi, F., Fortunato, S., & Castellano, C. (2008). Universality of citation distributions: Toward an objective measure of scientific impact. *Proceedings of the National Academy of Sciences, 105*(45), 17268–17272. https://doi.org/10.1073/pnas.0806977105

Rafols, I., Leydesdorff, L., O'Hare, A., Nightingale, P., & Stirling, A. (2012). How journal rankings can suppress interdisciplinary research: A comparison between Innovation Studies and Business & Management. *Research Policy, 41*(7), 1262–1282. https://doi.org/10.1016/j.respol.2012.03.015

Ruiz-Castillo, J., & Waltman, L. (2015). Field-normalized citation impact indicators using algorithmically constructed classification systems of science. *Journal of Informetrics, 9*(1), 102–117. https://doi.org/10.1016/j.joi.2014.11.010

SCImago. (2025). *SJR — SCImago Journal & Country Rank* [Portal]. Retrieved November 30, 2026, from https://www.scimagojr.com

Seglen, P. O. (1997). Why the impact factor of journals should not be used for evaluating research. *BMJ, 314*(7079), 498–502. https://doi.org/10.1136/bmj.314.7079.497

Üǧdüler, S., Van Geem, K. M., Denolf, R., Roosen, M., Mys, N., Ragaert, K., & De Meester, S. (2020). Towards closed-loop recycling of multilayer and coloured PET plastic waste by alkaline hydrolysis. *Green Chemistry, 22*(16), 5376–5394. https://doi.org/10.1039/d0gc00894j

Vargha, A., & Delaney, H. D. (2000). A critique and improvement of the CL common language effect size statistics of McGraw and Wong. *Journal of Educational and Behavioral Statistics, 25*(2), 101–132. https://doi.org/10.3102/10769986025002101

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2

Waltman, L. (2016). A review of the literature on citation impact indicators. *Journal of Informetrics, 10*(2), 365–391. https://doi.org/10.1016/j.joi.2016.02.007

Waltman, L., & van Eck, N. J. (2012). A new methodology for constructing a publication-level classification system of science. *Journal of the American Society for Information Science and Technology, 63*(12), 2378–2392. https://doi.org/10.1002/asi.22748

Waltman, L., van Eck, N. J., van Leeuwen, T. N., Visser, M. S., & van Raan, A. F. J. (2011). Towards a new crown indicator: Some theoretical considerations. *Journal of Informetrics, 5*(1), 37–47. https://doi.org/10.1016/j.joi.2010.08.001

Wang, J., Veugelers, R., & Stephan, P. (2017). Bias against novelty in science: A cautionary tale for users of bibliometric indicators. *Research Policy, 46*(8), 1416–1436. https://doi.org/10.1016/j.respol.2017.06.006

Yusim, Y., Trevisanello, E., Ruess, R., Richter, F. H., Mayer, A., Bresser, D., Passerini, S., Janek, J., & Henss, A. (2023). Evaluation and improvement of the stability of poly(ethylene oxide)-based solid-state batteries with high-voltage cathodes. *Angewandte Chemie International Edition, 62*(12), e202218316. https://doi.org/10.1002/anie.202218316

Zhang, G., Xue, T., Wang, L., Wang, S., Ke, C., & Zeng, R. (2024). FeCl~3~-catalyzed aerobic oxidative degradation of polystyrene to benzoic acid: Scope and mechanism. *Synlett, 35*(10), 1175–1179. https://doi.org/10.1055/a-2201-3964

Zuccala, A. (2006). Modeling the invisible college. *Journal of the American Society for Information Science and Technology, 57*(2), 152–168. https://doi.org/10.1002/asi.20256
