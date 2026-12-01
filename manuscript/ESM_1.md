# Supplementary Information

Article title: **One chemistry, three citation economies: Mechanistic commonality, epistemic fragmentation and evaluative asymmetry in polymer degradation research**

Journal: **Scientometrics**

Author: Xiangze Meng

Affiliation: Beijing Scienco Technology Co., Ltd., Beijing, China

ORCID: 0009-0003-3895-4352

Corresponding author: Xiangze Meng, meng_xz@yeah.net

All values are read programmatically from the released result files (https://github.com/Meng-Xiangze/polymer-field-silos). The frozen snapshot and the deduplicated candidate records are deposited at Zenodo (https://doi.org/10.5281/zenodo.24708400). OpenAlex two-year citedness (`2yr_mean_citedness`) and SCImago 2025 Cites / Doc. (2years) are reported to one decimal place and SCImago SJR to three decimal places. Journal-impact distributions are summarized by medians and percentiles only. Community keys used in code: `aging` = Polymer aging, `catalytic` = Chemical recycling, `battery` = Battery aging.

## Contents

Table S1. Retrieval, local filter, deduplication, pools, samples and precision spot-check  
Table S2. Author overlap and directed cross-citation (within samples and to the qualifying pools)  
Table S3. Shared principal-investigator identifiers  
Table S4. Method and research-object dictionary, abstract-reported prevalence and decomposed similarity  
Table S5. Top 12 journals per community with journal impact values  
Table S6. Journal-impact percentiles, tests, journal-level and journal-clustered bootstrap checks, and percentile matching  
Table S7. Full qualifying pools  
Table S8. Abstract availability  
Table S9. Recycling-boundary papers and document types  
Table S10. Paired chemical case studies: bibliographic verification  
Note S1. Offline zero-network reproduction protocol

## Table S1. Retrieval, local filter, deduplication, pools, samples and precision spot-check (2020–2026)

**(a) Retrieval, filtering and sampling rules**

| Step | Rule |
|---|---|
| Server retrieval | OpenAlex Works API, retrieved 1 December 2026. Filter `publication_year:2020-2026`, `type:article\|review`, `language:en`, and `title_and_abstract.search` with a three-class inclusion query (material AND community context AND aging or degradation). No journal seeding, no citation snowball. Paging by `page=`, partitioned by publication year, with half-year partitions for 2025 and 2026, so that every partition stayed below the 10,000-result limit of page-based paging (largest partition 8,515 records). Every partition was retrieved in full (retrieved count equal to the OpenAlex meta count). Full query strings are deposited in `data/queries.md` |
| Local qualification | Applied to the union of the three deduplicated server sets, so a record retrieved by one query can qualify for another community. On the served title and reconstructed abstract, all three classes must match. A title hit scores 2 and each abstract mention 1. Every class needs a score of at least 2, and the community-defining class must appear in the title or at least three times in the abstract. Records without a served abstract qualify only if the title alone matches all three classes |
| Shared exclusions | Biomedical and human aging, agriculture, metal-alloy aging, cement, asphalt and construction materials, heritage stone, electronics and radio frequency, remote sensing, food and beverage, molecular biology, photocatalytic water treatment, sol and solution aging, oil pollutants, organic photochemistry and hydrogen evolution |
| Polymer aging exclusions | Recycling intent (any Chemical recycling context term), battery and fuel-cell contexts, microplastic environmental toxicity, microplastic analytics, physical aging of polymer glasses and membranes, processing studies without an aging title, ablation and thermal protection, CO~2~ capture |
| Chemical recycling exclusions | Battery polymer components, biological and enzymatic routes, biopolymer-only substrates or feedstocks, self-immolative or triggered depolymerization, biological glycolysis |
| Battery aging title requirement | The title must name a polymer battery component: polymer, gel or solid polymer electrolyte, binder, separator, or a named polymer (for example PEO, PVDF, PTFE, PAN or any poly- name) |
| Battery aging exclusions | Fuel cells and electrolyzers without a battery, battery recycling, titles on sulfurized polyacrylonitrile (polymer as the active material), capacitor-only titles |
| Deduplication | Performed before the local filter. Same normalized title and year merged, keeping the journal version over repository or preprint copies. *Angewandte Chemie* (ISSN-L 0044-8249) and *Angewandte Chemie International Edition* (1433-7851) treated as one journal, and articles indexed in both counted once |
| Sampling | Simple random sample of 1,000 per pool with seed 20261201. Battery aging pool used in full |

**(b) Class definitions (case-insensitive regular expressions, abridged. The complete file is data/filter_terms.py)**

| Class | Polymer aging | Chemical recycling | Battery aging |
|---|---|---|---|
| Material | polymer(s), polymeric, plastic(s), elastomer(s), thermoplastic, thermoset, vitrimer, named polymers (polyethylene, polypropylene, polystyrene, polyurethane, polyamide, polyester, epoxy, silicone, rubber and others), or case-sensitive acronyms (PE, PP, PET, PVC, PLA, PMMA, EPDM and others) | same as Polymer aging | polymer electrolyte, gel or solid polymer electrolyte, polymer binder, polymer separator, poly(ethylene oxide), PVDF, polyacrylonitrile, polyolefin separator, or an acronym with an electrolyte, binder or separator role |
| Community context | UV, sunlight, xenon, outdoor, accelerated, thermal, oxidation, oxygen, ozone, humidity, moisture, water, seawater, radiation, service life, durability, lifetime, stabilizer, antioxidant, weathering | chemical recycling, upcycling, depolymerization, solvolysis, glycolysis, methanolysis, aminolysis, alcoholysis, hydrogenolysis, hydrocracking, chemolysis, catalytic pyrolysis, plastic pyrolysis or cracking, monomer recovery, closed-loop recycling, plastics to fuels or chemicals | battery, lithium-ion, lithium metal, sodium-ion, zinc-ion, lithium–sulfur, potassium-ion, solid-state battery |
| Aging or degradation | aging, ageing, UV- / thermally / heat-aged, aged samples, weathering, photo-oxidation, thermo-oxidation, oxidative degradation, photodegradation, hygrothermal, embrittlement, carbonyl index, service life, lifetime prediction | degradation (not degradable), depolymerization, cleavage, scission, decomposition, deconstruction, conversion, breakdown, hydrolysis, pyrolysis, solvolysis, cracking, upcycling | aging, ageing, degradation (not degradable), decomposition, failure, capacity fade, side reactions, thermal runaway, chain scission |

**(c) Counts**

| Quantity | Polymer aging | Chemical recycling | Battery aging |
|---|---:|---:|---:|
| Server candidates (inclusion query, after deduplication) | 57,928 | 15,730 | 2,509 |
| with a served abstract | 42,538 | 10,517 | 1,591 |
| without a served abstract | 15,390 | 5,213 | 918 |
| Pass the three-class local filter (union of the three server sets) | 6,157 | 6,743 | 136 |
| Removed by exclusions | 2,366 | 1,419 | 43 |
| Qualifying pool | 3,791 | 5,324 | 93 |
| Qualifying works retrieved by another community's query | 0 | 21 | 3 |
| Duplicate copies merged into qualifying records | 14 | 142 | 7 |
| of which *Angewandte* edition duplicates | 0 | 126 | 6 |
| Qualifying on title only (no abstract) | 882 | 1,628 | 5 |
| PDS works in qualifying pool | 197 | 63 | 0 |
| PDS share of qualifying pool | 5.2% | 1.2% | 0.0% |
| Sample | 1,000 | 1,000 | 93 |
| Precision spot-check (30 random sampled works) | 28 / 30 (93%) | 27 / 30 (90%) | 28 / 30 (93%) |

*Note.* Overlap between pools before exclusions: Polymer aging and Chemical recycling 42 records, Polymer aging and Battery aging 6, Chemical recycling and Battery aging 0. After exclusions all pairwise overlaps are 0. The Battery aging pool is small because it requires a polymer component named in the title, a battery context and an explicit aging term at once. Spot-check: 30 random works were drawn from each final sample (seed 20261202) and graded on title and abstract against one criterion, on topic if the work studies aging, degradation, failure or stability in the sense of that community. Lists with per-record grades are in `results/stage1/spotcheck_*.tsv`. Exclusion counts by rule are given in panel (e).

**(d) Qualifying works by publication year**

| Year | Polymer aging | Chemical recycling | Battery aging |
|---|---:|---:|---:|
| 2020 | 414 | 241 | 7 |
| 2021 | 415 | 340 | 4 |
| 2022 | 457 | 537 | 15 |
| 2023 | 533 | 697 | 14 |
| 2024 | 570 | 873 | 14 |
| 2025 | 630 | 1,186 | 18 |
| 2026 | 772 | 1,450 | 21 |

**(e) Records removed by each exclusion rule (a record can match several)**

| Community | Exclusion counts |
|---|---|
| Polymer aging | cement construction 757, biomedical human 433, microplastic env toxicity 420, photocatalysis water treatment 348, metal alloy aging 276, recycling intent 108, physical aging 92, agriculture 81, heritage stone 57, microplastic analytics 55, battery fuelcell 53, food beverage 48, electronics rf 33, organic photochem h2 29, biology molecular 26, processing without aging title 23, ablation thermal protection 13, oil pollutant 10, remote sensing 8, co2 capture 7, solution sol aging 5 |
| Chemical recycling | biological enzymatic route 536, photocatalysis water treatment 256, biomedical human 151, cement construction 149, metal alloy aging 125, agriculture 74, biopolymer substrate title 69, biopolymer feedstock 56, biopolymer only 54, food beverage 39, organic photochem h2 39, self immolative 37, biological glycolysis 18, biology molecular 13, battery component 11, electronics rf 10, heritage stone 10, remote sensing 4 |
| Battery aging | no polymer component in title 21, cement construction 7, biomedical human 7, metal alloy aging 6, battery recycling 6, photocatalysis water treatment 4, remote sensing 2, pan active material title 2, food beverage 2, capacitor only title 1 |

*Boundary example (recycling-intent exclusion).* Two papers on FeCl~3~-mediated, light-driven aerobic oxidation of polystyrene to benzoic acid show how the rule handles the boundary between Polymer aging and Chemical recycling. One is titled as chemical upcycling (Oh & Stache, 2022, *J. Am. Chem. Soc.*, https://doi.org/10.1021/jacs.2c01411) and qualifies for Chemical recycling. The other is titled as oxidative degradation (Zhang et al., 2024, *Synlett*, https://doi.org/10.1055/a-2201-3964) and would be assigned to Polymer aging on its title alone. Its abstract states a recycling purpose, so the recycling-intent exclusion removes it from Polymer aging, and it does not reach the salience threshold of the Chemical recycling context class. Community membership thus follows the stated purpose of a work rather than its title wording, and borderline records of this kind are left out rather than assigned to the wrong community.

## Table S2. Author overlap and directed cross-citation

**(a) Set sizes**

| Community | Papers | Authors | Last authors | Corresponding authors | PIs |
|---|---:|---:|---:|---:|---:|
| Polymer aging | 1,000 | 4,379 | 862 | 958 | 1,091 |
| Chemical recycling | 1,000 | 4,865 | 826 | 1,072 | 1,156 |
| Battery aging | 93 | 623 | 80 | 138 | 144 |

**(b) Pairwise overlap (count, % of the smaller set, Jaccard)**

| Pair | All authors | Last authors | Corresponding authors | PIs |
|---|---:|---:|---:|---:|
| Polymer aging vs Chemical recycling | 51 (1.16%, 0.0055) | 10 (1.21%, 0.0060) | 9 (0.94%, 0.0045) | 10 (0.92%, 0.0045) |
| Polymer aging vs Battery aging | 1 (0.16%, 0.0002) | 0 (0.00%, 0.0000) | 0 (0.00%, 0.0000) | 0 (0.00%, 0.0000) |
| Chemical recycling vs Battery aging | 3 (0.48%, 0.0005) | 0 (0.00%, 0.0000) | 1 (0.72%, 0.0008) | 1 (0.69%, 0.0008) |
| All three | 0 | 0 | 0 | 0 |

**(c) Directed citation to the complete qualifying pools (citing sample → cited pool)**

| Citing sample | Cited pool | Papers citing (%) | Matching references | Share of all references (%) | Median references per citing-sample paper |
|---|---|---:|---:|---:|---:|
| Polymer aging | Polymer aging | 543 (54.3) | 1,747 | 4.53 | 36 |
| Polymer aging | Chemical recycling | 34 (3.4) | 59 | 0.15 | 36 |
| Polymer aging | Battery aging | 0 (0.0) | 0 | 0.00 | 36 |
| Chemical recycling | Polymer aging | 44 (4.4) | 59 | 0.11 | 48 |
| Chemical recycling | Chemical recycling | 803 (80.3) | 7,633 | 13.61 | 48 |
| Chemical recycling | Battery aging | 0 (0.0) | 0 | 0.00 | 48 |
| Battery aging | Polymer aging | 0 (0.0) | 0 | 0.00 | 51 |
| Battery aging | Chemical recycling | 0 (0.0) | 0 | 0.00 | 51 |
| Battery aging | Battery aging | 31 (33.3) | 58 | 1.02 | 51 |

**(d) Directed citation within the samples (breadth and intensity)**

| Citing sample | Cited sample | Papers citing (%) | Matching references | Share of all references (%) | References per citing paper |
|---|---|---:|---:|---:|---:|
| Polymer aging | Polymer aging | 278 (27.8) | 480 | 1.24 | 1.73 |
| Polymer aging | Chemical recycling | 11 (1.1) | 17 | 0.04 | 1.55 |
| Polymer aging | Battery aging | 0 (0.0) | 0 | 0.00 | 0.00 |
| Chemical recycling | Polymer aging | 14 (1.4) | 15 | 0.03 | 1.07 |
| Chemical recycling | Chemical recycling | 536 (53.6) | 1,389 | 2.48 | 2.59 |
| Chemical recycling | Battery aging | 0 (0.0) | 0 | 0.00 | 0.00 |
| Battery aging | Polymer aging | 0 (0.0) | 0 | 0.00 | 0.00 |
| Battery aging | Chemical recycling | 0 (0.0) | 0 | 0.00 | 0.00 |
| Battery aging | Battery aging | 31 (33.3) | 58 | 1.02 | 1.87 |

*Note.* PI = corresponding author(s), else last author. References to records removed as duplicates in Table S1 (including *Angewandte* edition twins) are counted as references to the kept record. Rates within random samples are mechanically lower than rates to the complete pools, so the main text reports panel (c).

## Table S3. Shared principal-investigator identifiers

| Pair | OpenAlex author ID | Display name |
|---|---|---|
| Polymer aging vs Chemical recycling | A5029415107 | Zhen Huang |
| Polymer aging vs Chemical recycling | A5057991592 | Pouyan Ghabezi |
| Polymer aging vs Chemical recycling | A5062010382 | Julio Alejandro Rodríguez‐González |
| Polymer aging vs Chemical recycling | A5065944014 | Armando Gabriel McDonald |
| Polymer aging vs Chemical recycling | A5084509949 | Omid Zabihi |
| Polymer aging vs Chemical recycling | A5086791944 | Béla Fiser |
| Polymer aging vs Chemical recycling | A5088347786 | Xianming Zhang |
| Polymer aging vs Chemical recycling | A5089796940 | Shimei Xu |
| Polymer aging vs Chemical recycling | A5091586243 | M. Toufiq Reza |
| Polymer aging vs Chemical recycling | A5100711346 | Yu‐Zhong Wang |
| Chemical recycling vs Battery aging | A5057352058 | Wei‐Hsin Chen |

*Note.* No author identifier appears in all three samples. Identifiers were not manually disambiguated. Common names can merge distinct people in OpenAlex, which inflates the shared counts, and one person can be split across several identifiers, which deflates them, so the counts may be biased in either direction.

## Table S4. Method and research-object dictionary, abstract-reported prevalence (%) and decomposed similarity

**(a) Experimental and computational methods**

| Item | Category | Patterns (case-insensitive) | Polymer aging (n = 770) | Chemical recycling (n = 695) | Battery aging (n = 88) |
|---|---|---|---:|---:|---:|
| FTIR / ATR-FTIR | experimental | `\bATR-?FTIR\b · \bFT-?IR\b · \bFTIR\b · fourier[ -]?transform infrar` | 19.2 (148) | 7.1 (49) | 4.5 (4) |
| Raman spectroscopy | experimental | `\braman spectroscop · \braman scatter · \braman spectrum · \bmicro-?raman\b` | 1.2 (9) | 0.7 (5) | 1.1 (1) |
| XPS | experimental | `\bXPS\b · x-ray photoelectron` | 1.4 (11) | 1.0 (7) | 13.6 (12) |
| NMR | experimental | `\bNMR\b · nuclear magnetic resonance · \b[1-9]?H[ -]NMR\b · \b13C[ -]NMR\b` | 2.2 (17) | 3.9 (27) | 2.3 (2) |
| XRD / WAXS / SAXS | experimental | `\bXRD\b · \bWAX[DS]\b · \bSAX[DS]\b · x-ray diffraction · wide[ -]angle x-ray · small[ -]angle x-ray` | 3.6 (28) | 3.2 (22) | 0.0 (0) |
| SEM / TEM / AFM | experimental | `\bSEM\b · \bTEM\b · \bAFM\b · \bFE-?SEM\b · \bHRTEM\b · \bSTEM\b · scanning electron microscop · transmission electron microscop · atomic force microscop` | 17.4 (134) | 4.6 (32) | 4.5 (4) |
| DSC | experimental | `\bDSC\b · differential scanning calorimetr` | 8.6 (66) | 2.6 (18) | 1.1 (1) |
| TGA / TG-DTG | experimental | `\bTGA\b · \bDTG\b · \bTG-DTG\b · thermogravimetr` | 9.2 (71) | 5.6 (39) | 2.3 (2) |
| GPC / SEC | experimental | `\bGPC\b · \bSEC\b · gel permeation chromatograph · size[ -]exclusion chromatograph` | 1.9 (15) | 1.3 (9) | 0.0 (0) |
| DMA / rheology | experimental | `\bDMA\b · dynamic mechanical · \brheolog · \brheometr` | 7.9 (61) | 1.6 (11) | 1.1 (1) |
| GC-MS / Py-GC-MS / LC-MS / HPLC | experimental | `\bPy-?GC-?MS\b · \bGC-?MS\b · \bLC-?MS\b · \bHPLC\b · \bUHPLC\b · gas chromatograph · liquid chromatograph` | 1.6 (12) | 5.6 (39) | 1.1 (1) |
| UV-Vis | experimental | `\bUV-?Vis\b · \bUV/Vis\b · ultraviolet[ -]visible` | 0.4 (3) | 0.1 (1) | 0.0 (0) |
| EPR / ESR | experimental | `\bEPR\b · \bESR\b · electron paramagnetic · electron spin resonance` | 0.6 (5) | 0.6 (4) | 0.0 (0) |
| Mechanical / tensile testing | experimental | `tensile (?:test\|strength\|modulus\|propert) · mechanical (?:test\|propert\|strength) · elongation at break · young['’]?s modulus · stress[ -]strain` | 43.4 (334) | 10.6 (74) | 10.2 (9) |
| Electrochemical (EIS / CV / cycling) | experimental | `\bEIS\b · electrochemical impedance · cyclic voltammetr · galvanostatic · charge[–\-]?discharge · \bGITT\b · \bCV curves?\b · \belectrochemical\b · ionic conduct · \bcycling (?:performance\|stability\|life\|test\|behavior\|behaviour)` | 1.4 (11) | 3.5 (24) | 69.3 (61) |
| DFT / quantum chemistry | computational | `\bDFT\b · \bTD-?DFT\b · \bab initio\b · density functional · quantum chem · \bDFT-?D\d\b · \bB3LYP\b · \bPBE0\b` | 1.2 (9) | 4.5 (31) | 6.8 (6) |
| Molecular dynamics (MD / ReaxFF) | computational | `molecular dynamics · \bReaxFF\b · reactive MD · \bAIMD\b · \bMD simulation · \bMD stud` | 2.1 (16) | 0.9 (6) | 5.7 (5) |
| Monte Carlo / kMC | computational | `monte carlo · \bkMC\b · kinetic monte carlo` | 0.3 (2) | 0.0 (0) | 0.0 (0) |
| Machine learning / AI / neural nets | computational | `machine learning · deep learning · neural network · \bgraph neural · \brandom forest · \bsupport vector · \bXGBoost\b · \bartificial intelligence` | 0.8 (6) | 1.6 (11) | 0.0 (0) |
| Kinetic / continuum / FEM / phase-field / multiscale | computational | `kinetic model · microkinetic · \barrhenius\b · finite[ -]element · \bFEM\b · phase[ -]field · multiscale model · continuum model` | 6.6 (51) | 2.9 (20) | 2.3 (2) |

**(b) Polymer families and physicochemical processes**

| Item | Category | Patterns (case-insensitive) | Polymer aging (n = 770) | Chemical recycling (n = 695) | Battery aging (n = 88) |
|---|---|---|---:|---:|---:|
| Polyolefins (PE / PP) | backbone | `polyethylene · polypropylene · polyolefin · \bHDPE\b · \bLDPE\b · \bLLDPE\b · \bUHMWPE\b · \bXLPE\b · \biPP\b · \bPP matrix` | 24.5 (189) | 44.3 (308) | 10.2 (9) |
| Polyesters (PET / PLA / PCL) | backbone | `polyethylene terephthalate · poly\(ethylene terephthalate\) · \bPET\b · polylactide · poly\(lactic acid\) · \bPLA\b · polycaprolactone · \bPCL\b · polyester` | 9.9 (76) | 34.2 (238) | 1.1 (1) |
| Polyethers (PEO / PEG) | backbone | `poly\(ethylene oxide\) · polyethylene oxide · \bPEO\b · poly\(ethylene glycol\) · polyethylene glycol · \bPEG\b` | 1.2 (9) | 0.9 (6) | 31.8 (28) |
| Polyurethanes / polyamides / polyimides | backbone | `polyurethane · \bPU\b · polyamide · \bnylon\b · polyimide` | 11.4 (88) | 10.8 (75) | 4.5 (4) |
| Fluoropolymers (PVDF / PTFE) | backbone | `\bPVDF\b · polyvinylidene · poly\(vinylidene fluoride\) · \bPTFE\b · polytetrafluoroethylene · fluoropolymer` | 0.8 (6) | 0.3 (2) | 23.9 (21) |
| Polystyrene (PS) | backbone | `polystyrene · poly\(styrene\) · \bHIPS\b · \bPS (?:film\|waste\|plastic\|sample\|matrix\|foam\|bead)` | 3.5 (27) | 9.6 (67) | 1.1 (1) |
| Epoxy / acrylates / PMMA / PAN | backbone | `\bepoxy\b · \bPMMA\b · poly\(methyl methacrylate\) · polymethyl methacrylate · polyacrylonitrile · \bPAN\b · acrylate · \bacrylic\b` | 20.5 (158) | 5.6 (39) | 13.6 (12) |
| Chain scission / bond cleavage | physicochem | `chain scission · bond cleav · c[–\-]?c (?:bond )?(?:cleav\|scission\|break) · c[–\-]?o (?:bond )?(?:cleav\|scission\|break) · chain cleavage · backbone scission` | 4.8 (37) | 4.6 (32) | 3.4 (3) |
| Crosslinking / gelation | physicochem | `cross-?link · \bgelation\b · \bgel fraction · \bgel content` | 11.8 (91) | 5.9 (41) | 3.4 (3) |
| Free radicals / peroxyl / ROS / oxidation | physicochem | `free radical · \bperoxyl\b · hydroperoxide · \bROS\b · reactive oxygen · photo-?oxidat · thermo-?oxidat · thermal-oxidat · oxidative degradation · \boxidation of · oxidative ageing · oxidative aging` | 22.1 (170) | 2.2 (15) | 3.4 (3) |
| Hydrolysis / depolymerization | physicochem | `\bhydrolysis\b · \bhydrolytic\b · depolymeri[sz]` | 4.2 (32) | 31.2 (217) | 0.0 (0) |
| Crystallinity / Tg / mobility / diffusion | physicochem | `crystalline · crystallinity · amorphous · \bT_?g\b · glass transition · chain mobility · segmental motion · \bdiffusion\b · free volume` | 22.3 (172) | 8.9 (62) | 15.9 (14) |
| Thermal stability / decomposition | physicochem | `thermal stabi · thermal decompos · thermal degrad · heat stabi` | 13.2 (102) | 6.6 (46) | 4.5 (4) |
| Interface / surface chemistry / SEI | physicochem | `\binterfacial\b · \binterface\b · surface chem · surface oxid · \bSEI\b · solid electrolyte interphase` | 11.9 (92) | 3.2 (22) | 58.0 (51) |

**(c) Pairwise similarity of prevalence vectors**

| Item set | Pair | Cosine | Weighted Jaccard | Set Jaccard (shared / union present) |
|---|---|---:|---:|---:|
| All methods | Polymer aging vs Chemical recycling | 0.857 | 0.349 | 0.947 (18 / 19) |
| All methods | Polymer aging vs Battery aging | 0.210 | 0.167 | 0.368 (7 / 19) |
| All methods | Chemical recycling vs Battery aging | 0.374 | 0.271 | 0.389 (7 / 18) |
| Methods excluding mechanical testing | Polymer aging vs Chemical recycling | 0.805 | 0.394 | 0.944 (17 / 18) |
| Methods excluding mechanical testing | Polymer aging vs Battery aging | 0.164 | 0.150 | 0.333 (6 / 18) |
| Methods excluding mechanical testing | Chemical recycling vs Battery aging | 0.363 | 0.217 | 0.353 (6 / 17) |
| Polymer material families | Polymer aging vs Chemical recycling | 0.822 | 0.454 | 0.857 (6 / 7) |
| Polymer material families | Polymer aging vs Battery aging | 0.422 | 0.260 | 0.714 (5 / 7) |
| Polymer material families | Chemical recycling vs Battery aging | 0.262 | 0.141 | 0.571 (4 / 7) |
| Physicochemical processes and properties | Polymer aging vs Chemical recycling | 0.451 | 0.302 | 1.000 (7 / 7) |
| Physicochemical processes and properties | Polymer aging vs Battery aging | 0.531 | 0.313 | 0.857 (6 / 7) |
| Physicochemical processes and properties | Chemical recycling vs Battery aging | 0.193 | 0.204 | 0.857 (6 / 7) |
| All research objects | Polymer aging vs Chemical recycling | 0.648 | 0.380 | 0.929 (13 / 14) |
| All research objects | Polymer aging vs Battery aging | 0.484 | 0.287 | 0.786 (11 / 14) |
| All research objects | Chemical recycling vs Battery aging | 0.211 | 0.168 | 0.714 (10 / 14) |

| Pair | Mechanical testing share of the method dot product (%) |
|---|---:|
| Polymer aging vs Chemical recycling | 55.6 |
| Polymer aging vs Battery aging | 54.7 |
| Chemical recycling vs Battery aging | 22.2 |

*Note.* Denominators are papers with a non-empty reconstructed abstract. An item is present in a community if its prevalence is at least 5% or at least three papers mention it. Cells give prevalence (%) and count. Patterns are Python regular expressions matched case-insensitively, where `\b` marks a word boundary and `·` separates alternative patterns of one item. Because the corpus definition also reads abstracts, process items that overlap the selection classes (oxidation, hydrolysis, depolymerization) partly reflect the definitions.

## Table S5. Top 12 journals per community with journal impact values

| Community | Rank | Journal | Papers (%) | OpenAlex 2-yr citedness | SCImago Cites / Doc. (2years) | SCImago SJR |
|---|---:|---|---:|---:|---:|---:|
| Polymer aging | 1 | Polymers | 86 (8.6) | 7.3 | 6.1 | 0.928 |
| Polymer aging | 2 | Polymer Degradation and Stability | 51 (5.1) | 8.7 | 8.5 | 1.246 |
| Polymer aging | 3 | Polymer Composites | 31 (3.1) | 5.3 | 5.5 | 0.762 |
| Polymer aging | 4 | Journal of Applied Polymer Science | 31 (3.1) | 3.1 | 3.2 | 0.524 |
| Polymer aging | 5 | Polymer Engineering and Science | 19 (1.9) | 3.9 | 3.9 | 0.564 |
| Polymer aging | 6 | IEEE Transactions on Dielectrics and Electrical Insulation | 18 (1.8) | 3.9 | 4.4 | 0.942 |
| Polymer aging | 7 | Materials | 13 (1.3) | 4.6 | 3.9 | 0.617 |
| Polymer aging | 8 | Polymer Testing | 12 (1.2) | 7.0 | 6.5 | 1.001 |
| Polymer aging | 9 | Polymer | 12 (1.2) | 5.0 | 5.1 | 0.826 |
| Polymer aging | 10 | Energies | 10 (1.0) | 6.0 | 4.6 | 0.748 |
| Polymer aging | 11 | Journal of Composite Materials | 10 (1.0) | 3.1 | 3.2 | 0.488 |
| Polymer aging | 12 | Materials Research Express | 9 (0.9) | 3.0 | 2.7 | 0.442 |
| Chemical recycling | 1 | ACS Sustainable Chemistry & Engineering | 46 (4.6) | 7.9 | 7.6 | 1.410 |
| Chemical recycling | 2 | Chemical Engineering Journal | 32 (3.2) | 13.1 | 12.9 | 2.259 |
| Chemical recycling | 3 | Journal of Analytical and Applied Pyrolysis | 31 (3.1) | 7.6 | 6.9 | 1.196 |
| Chemical recycling | 4 | Angewandte Chemie International Edition | 27 (2.7) | 16.6 | 18.0 | 5.495 |
| Chemical recycling | 5 | Journal of Environmental Chemical Engineering | 24 (2.4) | 8.5 | 8.1 | 1.273 |
| Chemical recycling | 6 | Green Chemistry | 20 (2.0) | 10.7 | 10.4 | 1.811 |
| Chemical recycling | 7 | Fuel | 20 (2.0) | 8.8 | 8.6 | 1.477 |
| Chemical recycling | 8 | Polymers | 19 (1.9) | 7.3 | 6.1 | 0.928 |
| Chemical recycling | 9 | Industrial & Engineering Chemistry Research | 19 (1.9) | 4.2 | 4.1 | 0.756 |
| Chemical recycling | 10 | ChemSusChem | 18 (1.8) | 5.8 | 6.3 | 1.379 |
| Chemical recycling | 11 | Journal of the American Chemical Society | 17 (1.7) | 17.7 | 15.5 | 5.491 |
| Chemical recycling | 12 | Applied Catalysis B: Environmental | 14 (1.4) | 20.1 | 21.0 | 4.415 |
| Battery aging | 1 | ACS Applied Energy Materials | 8 (8.6) | 5.7 | 5.4 | 1.122 |
| Battery aging | 2 | Advanced Functional Materials | 7 (7.5) | 18.5 | 20.0 | 5.022 |
| Battery aging | 3 | Angewandte Chemie International Edition | 7 (7.5) | 16.6 | 18.0 | 5.495 |
| Battery aging | 4 | Advanced Energy Materials | 4 (4.3) | 20.6 | 25.7 | 7.677 |
| Battery aging | 5 | Energy & Environmental Materials | 4 (4.3) | 13.4 | 14.3 | 3.290 |
| Battery aging | 6 | Journal of The Electrochemical Society | 4 (4.3) | 3.9 | 3.0 | 0.729 |
| Battery aging | 7 | Journal of Materials Chemistry A | 3 (3.2) | 9.2 | 8.7 | 1.949 |
| Battery aging | 8 | ACS Applied Materials & Interfaces | 3 (3.2) | 8.3 | 7.7 | 1.614 |
| Battery aging | 9 | ACS Applied Polymer Materials | 3 (3.2) | 5.5 | 5.2 | 0.889 |
| Battery aging | 10 | Nano Research | 3 (3.2) | 8.9 | 9.1 | 1.980 |
| Battery aging | 11 | Scientific Reports | 2 (2.2) | 6.6 | 5.0 | 0.893 |
| Battery aging | 12 | Advanced Materials | 2 (2.2) | 26.2 | 28.4 | 8.266 |

| Pair | Journals shared | Jaccard | Cosine |
|---|---:|---:|---:|
| Polymer aging vs Chemical recycling | 101 | 0.146 | 0.289 |
| Polymer aging vs Battery aging | 20 | 0.045 | 0.085 |
| Chemical recycling vs Battery aging | 28 | 0.070 | 0.249 |

*Note.* Sources per sample: 415, 376 and 50, of which 16 are shared by all three. Sources include a few repositories and book series. PDS = *Polymer Degradation and Stability*.

## Table S6. Journal-impact percentiles, tests, journal-level and journal-clustered bootstrap checks, and percentile matching

**(a) Paper-level percentiles**

| Indicator | Community | *n* | P10 | P25 | Median | P75 | P90 | ≥10 (%) | ≥15 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenAlex 2-yr citedness | Polymer aging | 980 | 0.8 | 2.9 | 4.8 | 7.3 | 8.7 | 5.4 | 0.7 |
| OpenAlex 2-yr citedness | Chemical recycling | 968 | 2.3 | 4.6 | 7.6 | 10.7 | 16.6 | 27.1 | 11.8 |
| OpenAlex 2-yr citedness | Battery aging | 92 | 3.6 | 5.5 | 8.3 | 16.6 | 18.5 | 39.1 | 26.1 |
| SCImago Cites / Doc. (2years) | Polymer aging | 902 | 1.6 | 3.2 | 4.8 | 6.1 | 8.5 | 4.7 | 1.3 |
| SCImago Cites / Doc. (2years) | Chemical recycling | 894 | 3.5 | 4.9 | 7.2 | 10.4 | 16.1 | 27.3 | 12.4 |
| SCImago Cites / Doc. (2years) | Battery aging | 92 | 3.0 | 5.1 | 7.7 | 16.5 | 20.0 | 38.0 | 26.1 |

**(b) Paper-level two-sided Mann–Whitney tests (*U* for the first-named community)**

| Indicator | Pair | *U* | *p* |
|---|---|---:|---:|
| OpenAlex | Polymer aging vs Chemical recycling | 293,013.5 | 2.5 × 10^−48^ |
| OpenAlex | Polymer aging vs Battery aging | 22,814.5 | 4.3 × 10^−15^ |
| OpenAlex | Chemical recycling vs Battery aging | 38,053.0 | 0.021 |
| SCImago | Polymer aging vs Chemical recycling | 231,748.0 | 6.8 × 10^−55^ |
| SCImago | Polymer aging vs Battery aging | 23,479.0 | 6.4 × 10^−12^ |
| SCImago | Chemical recycling vs Battery aging | 37,164.0 | 0.13 |

**(c) Journal-level (deduplicated) medians and Mann–Whitney tests**

| Indicator | Community | Journals | Journal-level median |
|---|---|---:|---:|
| OpenAlex | Polymer aging | 401 | 3.5 |
| OpenAlex | Chemical recycling | 360 | 4.9 |
| OpenAlex | Battery aging | 49 | 7.3 |
| SCImago | Polymer aging | 340 | 3.8 |
| SCImago | Chemical recycling | 293 | 5.5 |
| SCImago | Battery aging | 49 | 6.4 |

| Indicator | Pair | Journals | *U* | *p* | *A* |
|---|---|---:|---:|---:|---:|
| OpenAlex | Polymer aging vs Chemical recycling | 401 / 360 | 56,614.5 | 2.7 × 10^−7^ | 0.392 |
| OpenAlex | Polymer aging vs Battery aging | 401 / 49 | 4,700.0 | 2.5 × 10^−9^ | 0.239 |
| OpenAlex | Chemical recycling vs Battery aging | 360 / 49 | 6,276.0 | 1.1 × 10^−3^ | 0.356 |
| SCImago | Polymer aging vs Chemical recycling | 340 / 293 | 34,534.5 | 2.8 × 10^−11^ | 0.347 |
| SCImago | Polymer aging vs Battery aging | 340 / 49 | 4,584.0 | 3.6 × 10^−7^ | 0.275 |
| SCImago | Chemical recycling vs Battery aging | 293 / 49 | 6,070.0 | 0.084 | 0.423 |

**(d) Joint journal-clustered bootstrap (journals resampled from the union of all three communities, seed 42, *B* = 10,000)**

| Indicator | Community or pair | Paper-weighted median or median difference | 95% CI | *p*~boot~ |
|---|---|---:|---|---:|
| OpenAlex | Polymer aging | 4.8 | [3.9, 6.0] | |
| OpenAlex | Chemical recycling | 7.6 | [6.3, 8.4] | |
| OpenAlex | Battery aging | 8.3 | [5.7, 13.4] | |
| OpenAlex | Polymer aging vs Chemical recycling | −2.8 | [−4.0, −1.2] | 0.0026 |
| OpenAlex | Polymer aging vs Battery aging | −3.5 | [−8.8, −0.5] | 0.0100 |
| OpenAlex | Chemical recycling vs Battery aging | −0.7 | [−5.8, 2.0] | 0.54 |
| SCImago | Polymer aging | 4.8 | [3.9, 6.0] | |
| SCImago | Chemical recycling | 7.2 | [6.2, 8.1] | |
| SCImago | Battery aging | 7.7 | [5.4, 14.1] | |
| SCImago | Polymer aging vs Chemical recycling | −2.3 | [−3.7, −0.9] | 0.0010 |
| SCImago | Polymer aging vs Battery aging | −2.8 | [−9.1, −0.1] | 0.048 |
| SCImago | Chemical recycling vs Battery aging | −0.5 | [−6.5, 2.2] | 0.78 |

**(e) Percentile matching (OpenAlex 2-yr citedness)**

| Community | *n* | PDS block in Polymer aging (percentile range) | Midpoint percentile | Value at that percentile | Nearest journals (value, papers) |
|---|---:|---|---:|---:|---|
| Polymer aging | 980 | 86.7–91.9 | 89.3 | 8.7 | Polymer Degradation and Stability (8.7, n=51), Fuel (8.8, n=1), NanoImpact (8.8, n=1) |
| Chemical recycling | 968 | 86.7–91.9 | 89.3 | 16.6 | Angewandte Chemie International Edition (16.6, n=27), Journal of Energy Chemistry (16.6, n=5), Accounts of Chemical Research (16.7, n=2) |
| Battery aging | 92 | 86.7–91.9 | 89.3 | 18.5 | Advanced Functional Materials (18.5, n=7), Carbon Energy (17.2, n=1), Angewandte Chemie International Edition (16.6, n=7) |

**(f) Percentile position of reference journals in each community**

| Journal | 2-yr citedness | Community | Percentile range (tied block) | Midpoint percentile | Community median |
|---|---:|---|---|---:|---:|
| *Polymer Degradation and Stability* | 8.7 | Polymer aging | 86.7–91.9 | 89.3 | 4.8 |
| *Polymer Degradation and Stability* | 8.7 | Chemical recycling | 63.8–65.1 | 64.5 | 7.6 |
| *Polymer Degradation and Stability* | 8.7 | Battery aging | 52.2–52.2 | 52.2 | 8.3 |
| *Polymer* | 5.0 | Polymer aging | 51.9–53.6 | 52.8 | 4.8 |
| *Polymer* | 5.0 | Chemical recycling | 27.3–28.4 | 27.8 | 7.6 |
| *Polymer* | 5.0 | Battery aging | 21.7–21.7 | 21.7 | 8.3 |
| *Macromolecules* | 5.9 | Polymer aging | 61.9–62.2 | 62.1 | 4.8 |
| *Macromolecules* | 5.9 | Chemical recycling | 35.8–37.2 | 36.5 | 7.6 |
| *Macromolecules* | 5.9 | Battery aging | 39.1–39.1 | 39.1 | 8.3 |

**(g) Percentile matching for two further reference journals (OpenAlex 2-yr citedness)**

| Anchor journal (value) | Community | *n* | Anchor block in Polymer aging (percentile range) | Midpoint percentile | Value at that percentile | Nearest journals (value, papers) |
|---|---|---:|---|---:|---:|---|
| *Polymer* (5.0) | Polymer aging | 980 | 51.9–53.6 | 52.8 | 5.0 | Polymer (5.0, n=12), Applied Sciences (5.0, n=4), ACS ES&T Water (4.9, n=1) |
| *Polymer* (5.0) | Chemical recycling | 968 | 51.9–53.6 | 52.8 | 7.6 | Journal of Analytical and Applied Pyrolysis (7.6, n=31), Journal of the Taiwan Institute of Chemical Engineers (7.7, n=2), Chem & Bio Engineering (7.7, n=1) |
| *Polymer* (5.0) | Battery aging | 92 | 51.9–53.6 | 52.8 | 8.9 | Nano Research (8.9, n=3), Journal of Power Sources (9.1, n=1), Journal of Materials Chemistry A (9.2, n=3) |
| *Macromolecules* (5.9) | Polymer aging | 980 | 61.9–62.2 | 62.1 | 5.9 | Macromolecules (5.9, n=3), Advances in Polymer Technology (5.8, n=1), Journal of Sound and Vibration (5.9, n=1) |
| *Macromolecules* (5.9) | Chemical recycling | 968 | 61.9–62.2 | 62.1 | 8.5 | Journal of Environmental Chemical Engineering (8.5, n=24), Fuel Processing Technology (8.4, n=9), Environmental Pollution (8.6, n=2) |
| *Macromolecules* (5.9) | Battery aging | 92 | 61.9–62.2 | 62.1 | 10.6 | Small (10.9, n=2), Communications Materials (10.3, n=1), Cleaner Engineering and Technology (11.4, n=1) |

*Note.* In panel (e), the PDS block in Polymer aging is the range occupied by the 51 PDS papers sharing one value, and its midpoint is used for all three communities. Panel (g) applies the same procedure to *Polymer* (Elsevier) and *Macromolecules* (American Chemical Society), two typical general polymer journals that have long been widely recognized in the field. An independent bootstrap that resamples journals separately within each community (not shown) gives the same conclusions as panel (d). Values at the percentile use linear interpolation. Coverage: OpenAlex 980, 968 and 92 papers, SCImago 902, 894 and 92. Missing values are sources without an OpenAlex value or SCImago match, mostly repositories and book series.

## Table S7. Full qualifying pools (all works with an OpenAlex value)

| Community | Pool | Coverage (%) | P10 | P25 | Median | P75 | P90 | ≥10 (%) | ≥15 (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Polymer aging | 3,791 | 97.8 | 1.0 | 3.1 | 4.9 | 7.3 | 8.7 | 5.6 | 0.4 |
| Chemical recycling | 5,324 | 97.2 | 1.9 | 4.4 | 7.4 | 10.7 | 16.6 | 26.4 | 10.9 |
| Battery aging | 93 | 98.9 | 3.6 | 5.5 | 8.3 | 16.6 | 18.5 | 39.1 | 26.1 |

| Pair | *n* | *U* | *p* | *A* |
|---|---:|---:|---:|---:|
| Polymer aging vs Chemical recycling | 3,708 / 5,175 | 6,298,814.5 | 2.6 × 10^−168^ | 0.328 |
| Polymer aging vs Battery aging | 3,708 / 92 | 89,368.0 | 5.5 × 10^−15^ | 0.262 |
| Chemical recycling vs Battery aging | 5,175 / 92 | 200,002.5 | 0.008 | 0.420 |

## Table S8. Abstract availability (samples)

| Subset | Community | PDS share (%) | *n* | P25 | Median | P75 | ≥15 (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| all | Polymer aging | 5.2 | 980 | 2.9 | 4.8 | 7.3 | 0.7 |
| all | Chemical recycling | 1.2 | 968 | 4.6 | 7.6 | 10.7 | 11.8 |
| all | Battery aging | 0.0 | 92 | 5.5 | 8.3 | 16.6 | 26.1 |
| with abstract | Polymer aging | 2.1 | 754 | 2.4 | 4.2 | 7.0 | 0.8 |
| with abstract | Chemical recycling | 0.3 | 665 | 3.9 | 6.4 | 9.0 | 12.5 |
| with abstract | Battery aging | 0.0 | 87 | 5.4 | 8.3 | 15.1 | 25.3 |
| without abstract | Polymer aging | 15.5 | 226 | 4.8 | 6.7 | 8.7 | 0.4 |
| without abstract | Chemical recycling | 3.3 | 303 | 7.4 | 8.8 | 11.9 | 10.2 |
| without abstract | Battery aging | 0.0 | 5 | 5.7 | 9.1 | 16.6 | 40.0 |

| Subset | Pair | *n* | *U* | *p* | *A* |
|---|---|---:|---:|---:|---:|
| with abstract | Polymer aging vs Chemical recycling | 754 / 665 | 166,273.0 | 5.7 × 10^−28^ | 0.332 |
| with abstract | Polymer aging vs Battery aging | 754 / 87 | 14,547.5 | 1.7 × 10^−17^ | 0.222 |
| with abstract | Chemical recycling vs Battery aging | 665 / 87 | 22,173.5 | 3.9 × 10^−4^ | 0.383 |

*Note.* An abstract is available when OpenAlex serves an abstract inverted index. Records without one qualify only on a title match, which under-represents publishers that withhold abstracts.

## Table S9. Recycling-boundary papers and document types

**(a) Polymer aging papers mentioning recycling-related terms (title or abstract)**

| Variant | Papers | Median | P25 | P75 | ≥15 (%) | Citing the Chemical recycling sample | Cited by Chemical recycling sample papers | *p* vs Chemical recycling | *p* vs Battery aging |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full sample | 1,000 | 4.8 | 2.9 | 7.3 | 0.7 | 11 | 14 | 2.5 × 10^−48^ | 4.3 × 10^−15^ |
| Excluding flagged papers | 914 | 4.8 | 2.8 | 7.3 | 0.7 | 8 | 9 | 4.5 × 10^−48^ | 2.7 × 10^−15^ |
| Flagged papers only | 86 | 5.3 | 3.1 | 7.4 | 1.2 | 3 | 6 | – | – |

*Note.* Scan expression: recycl-, upcycl-, depolymeri[sz]-, valori[sz]-, recover-, reclam-, devulcani[sz]-, circular-, chemolys-, solvolys-, pyrolys-. All flagged papers are removed in the conservative variant, without manual classification. Recycling intent is already excluded from the Polymer aging pool, so most flags are incidental mentions (for example elastic recovery).

**(b) Document types and journal impact without reviews**

| Community | Articles | Reviews | Median, all | Median, articles only | ≥15 (%), articles only |
|---|---:|---:|---:|---:|---:|
| Polymer aging | 992 | 8 | 4.8 | 4.8 | 0.6 |
| Chemical recycling | 972 | 28 | 7.6 | 7.6 | 11.7 |
| Battery aging | 92 | 1 | 8.3 | 8.3 | 25.3 |

| Pair (articles only) | *U* | *p* | *A* |
|---|---:|---:|---:|
| Polymer aging vs Chemical recycling | 280,162.0 | 1.5 × 10^−48^ | 0.307 |
| Polymer aging vs Battery aging | 22,474.5 | 7.9 × 10^−15^ | 0.254 |
| Chemical recycling vs Battery aging | 36,946.0 | 0.032 | 0.432 |

## Table S10. Paired chemical case studies: bibliographic verification

Candidate pairs were identified in the qualifying pools as papers from different communities that study the same polymer and share chemical transformations (partial reaction steps, not identical complete mechanisms), and were read in full text or abstract to confirm them. Every DOI was resolved against Crossref, and title, author list and journal were compared with the OpenAlex record.

**(a) Bibliographic records (OpenAlex snapshot, verified against Crossref)**

| Case | Community | OpenAlex ID | Authors (n) | Year: OpenAlex / Crossref issue | Title | Journal, volume, pages | DOI |
|---:|---|---|---|---|---|---|---|
| 1 | Polymer aging | W3012250639 | Suzanne Morsch … Klaus‐Jochen Eichhorn (7) | 2020 / 2020 | Examining the early stages of thermal oxidative degradation in epoxy-amine resins | *Polymer Degradation and Stability*, 176, 109147 | 10.1016/j.polymdegradstab.2020.109147 |
| 1 | Chemical recycling | W4395076755 | Lulu Liu … Yu‐Zhong Wang (5) | 2024 / 2024 | An Integrative Chemical Recycling Approach for Catalytic Oxidation of Epoxy Resin and in situ Separation of Degraded Products | *Angewandte Chemie International Edition*, 63, e202405912 | 10.1002/anie.202405912 |
| 2 | Polymer aging | W4380147706 | Maël Arhant … Pierre‐Yves Le Gac (3) | 2023 / 2023 | Non-Arrhenian hydrolysis of polyethylene terephthalate – A 5-year long aging study above and below the glass transition temperature | *Polymer Degradation and Stability*, 215, 110439 | 10.1016/j.polymdegradstab.2023.110439 |
| 2 | Chemical recycling | W3044251805 | Sibel Üǧdüler … Steven De Meester (7) | 2020 / 2020 | Towards closed-loop recycling of multilayer and coloured PET plastic waste by alkaline hydrolysis | *Green Chemistry*, 22, 5376-5394 | 10.1039/d0gc00894j |
| 3 | Polymer aging | W3092190428 | Molly E. Payne … Scott M. Grayson (5) | 2020 / 2021 | Mass spectrometry investigation into the oxidative degradation of poly(ethylene glycol) | *Polymer Degradation and Stability*, 183, 109388 | 10.1016/j.polymdegradstab.2020.109388 |
| 3 | Battery aging | W4315436864 | Yuriy Yusim … Anja Henß (9) | 2023 / 2023 | Evaluation and Improvement of the Stability of Poly(ethylene oxide)‐based Solid‐state Batteries with High‐Voltage Cathodes | *Angewandte Chemie International Edition*, 62, e202218316 | 10.1002/anie.202218316 |

**(b) Shared chemistry, journal values and citation links**

| Case | Polymer | Shared chemistry and main differences | Community | OpenAlex 2yr | SCImago Cites/Doc (2yr) | Citations received | Cites partner | Cited by partner |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | Epoxy–amine networks (DGEBA-type) | Shared chemistry: oxidation of amine cross-links in epoxy networks. Full pathways differ (early thermal oxidation vs. chemical oxidative recycling) | Polymer aging | 8.7 | 8.5 | 82 | No | No |
| 1 |  |  | Chemical recycling | 16.6 | 18.0 | 41 | No | No |
| 2 | Poly(ethylene terephthalate) (PET) | Shared step: ester-bond hydrolysis of PET. Conditions differ (long-term hydrolytic aging vs. catalyst-free alkaline hydrolysis) | Polymer aging | 8.7 | 8.5 | 23 | No | No |
| 2 |  |  | Chemical recycling | 10.7 | 10.4 | 570 | No | No |
| 3 | Poly(ethylene oxide)/poly(ethylene glycol) | Related polyether oxidation chemistry: bulk H2O2 oxidation of PEG vs. interfacial oxidation products (XPS) in a study of Li-dendrite-driven cell failure | Polymer aging | 8.7 | 8.5 | 44 | No | No |
| 3 |  |  | Battery aging | 16.6 | 18.0 | 90 | No | No |

*Note.* Crossref titles and author counts match OpenAlex for all six works. *Polymer Degradation and Stability* 183, 109388 carries an online year of 2020 in OpenAlex and an issue year of 2021 in Crossref, and the reference list cites the issue year. Citations received are OpenAlex `cited_by_count` at the time of the original verification. The Chemical recycling paper of case 1 and the Battery aging paper of case 3 are in the random samples, and the other four papers are in the qualifying pools.

## Note S1. Offline zero-network reproduction protocol

1. Obtain the repository: `git clone https://github.com/Meng-Xiangze/polymer-field-silos.git` and `cd polymer-field-silos`.
2. Create an environment (Python ≥ 3.11): `python3 -m venv .venv` and `.venv/bin/pip install -r requirements.txt`.
3. Stage 1 (retrieval and filtering) is documented in `data/queries.md`. The local filter is `data/filter_terms.py`, the driver `scripts/stage1/filter_dedup_sample.py` applies it to `data/raw/derived_records.jsonl` (deposited at Zenodo, https://doi.org/10.5281/zenodo.24708400, decompress into `data/raw/`), and the qualifying lists with the seeded sample flags are `results/stage1/qualifying_*.csv`. `scripts/stage1/build_snapshot.py` writes the frozen snapshot to `data/snapshot/`.
4. The frozen snapshot contains `pool_{aging,catalytic,battery}.jsonl` (9,208 qualifying works) and `works_*.jsonl` (2,093 sampled works) with authorships, `referenced_works` and `abstract_inverted_index`, together with cached OpenAlex Sources records. These files are deposited at Zenodo (https://doi.org/10.5281/zenodo.24708400). Download them and decompress the snapshot files into `data/snapshot/`. Running the offline scripts in `scripts/` regenerates all tables in this document and Figures 1–6 without network calls.
5. SCImago Journal & Country Rank data are not redistributed. Download the 2025 edition from https://www.scimagojr.com/journalrank.php (Year 2025, all other filters at their defaults, 'Download data') and save the semicolon-separated export unchanged as `data/scimagojr_2025.csv`. The scripts normalize every ISSN listed by SCImago and every ISSN-L and ISSN of the cached OpenAlex Sources records, take the first SCImago record matching each journal, and assign each paper the Cites / Doc. (2years) and SJR values of its journal. Without this file, the scripts that need SCImago values stop with an explanatory message.
6. Expected checkpoints: samples {aging: 1000, catalytic: 1000, battery: 93}, OpenAlex coverage 980 / 968 / 92, paper-level medians 4.8 / 7.6 / 8.3, PDS midpoint percentile in Polymer aging 89.3.
7. Optional online refresh re-queries the OpenAlex API, and values will then reflect the OpenAlex release current at that time.

