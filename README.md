# 三个相邻高分子领域的作者交叉、方法/对象相似、期刊分布与期刊影响（2020–2026）


> **v4 label note (2026-11-30).** The second community is now labelled *Chemical plastic recycling* (display label "Chemical" in Figures 1–4), because the sample also contains non-catalytic routes such as catalyst-free alkaline hydrolysis. Internal keys and file names (`catalytic`) are unchanged, so all statistics are identical. Case-study descriptions in `analyze_sensitivity.py` now state shared partial reaction steps rather than identical mechanisms.

# Author overlap, method/object similarity, journal distributions, and journal impact across three adjacent polymer fields (2020–2026)

传统高分子老化与降解、高分子化学回收（含催化与非催化路线）、聚合物电池老化，共用同一套物理化学底座，却常常互相“装看不见”。本仓库给出一套可重复的 OpenAlex 抽样分析：作者与互引交叉很低，但表征/计算方法与部分研究对象明显共享。

Traditional polymer aging & degradation, chemical plastic recycling (catalytic and non-catalytic), and polymer-battery aging share a common physicochemical base, yet often treat one another as distant neighbours. This repository is a reproducible OpenAlex sampling study: **author and citation overlap is tiny**, while **characterization/computation methods—and some research objects—are substantially shared**.

数据来源 / Source: [OpenAlex](https://openalex.org) Works API。作者消歧使用 OpenAlex `author.id`。

---

## 要点 / Highlights

- **论文样本完全不相交**（400 / 309 / 264 篇），见 `overlap_summary.png` 图 c。
- **PI（通讯作者，缺省则末位作者）两两重合仅约 1%**（6 / 4 / 3 人；三领域共同 PI = 0）。全部作者两两重合亦低于 2%；三领域共同作者经人工核对后仍为 **1 人**（四川大学王玉忠）。
- **互引是有方向的**：化学回收 → 老化 9.7%，老化 → 化学回收 4.2%；电池几乎不引另外两领域（0.0% / 0.4%）。对角线是样本内自引覆盖率。
- **方法向量**（仅在重构摘要上做关键词匹配，不检索标题，以免与标题筛选的样本构建循环论证）：老化–化学回收余弦 **0.777**（同一套 FTIR / 力学 / 显微 / TGA 工具箱），但电池以电化学为主（83.7%），与另外两领域的方法余弦降至 0.248–0.342。
- **研究对象**：三领域共享 6 类要素（聚烯烃、交联、自由基/氧化、结晶/Tg/扩散等）；老化以氧化/自由基（63.5%）为主，化学回收以聚烯烃（42.4%）/聚酯（40.1%）+ 水解解聚（40.7%）为主，电池以界面/SEI（59.8%）和 PEO/PEG（26.1%）为主。
- **期刊**：老化与化学回收的期刊分布余弦在计入 *Polymer Degradation and Stability*（PDS）时高达 **0.91**，**剔除 PDS 后降至 0.28**。PDS 是老化样本的显式种子来源（见方法），必须单独报告。
- **统一年份期刊影响**（OpenAlex `2yr_mean_citedness`：2025 年对 2023–2024 年论文的引用 / 这两年发文量；覆盖 972/973 = 99.9%）：老化、化学回收、电池的论文级中位数为 **8.7 / 8.7 / 16.6**；≥15 的论文占比为 **1.0% / 19.8% / 58.7%**。三组两两 Mann–Whitney U 均 *p* < 10⁻¹³。剔除 PDS 后，老化中位数降至 6.9，化学回收升至 10.6，电池不变。这不是 Clarivate JIF，也不是 Elsevier CiteScore。

Papers in the three samples are **completely disjoint**. PI overlap is **~1%**. Method-profile cosine (keyword matching on abstracts only) is **high for aging vs. chemical recycling (0.777)** and lower once batteries (electrochemistry-dominated) enter. Journal-distribution cosine between aging and catalytic is **0.91 including PDS, 0.28 excluding PDS**. On a unified 2025-window 2-year mean citedness, the share of papers in journals ≥15 is **1.0% (aging) vs 19.8% (catalytic) vs 58.7% (battery)**.

---

## 图 / Figures

主图为英文出版级矢量图（`*_en.svg`）；同目录保留中文对照版。图中不含总标题、脚注或数字 KPI 栏；方法细节见本说明。PNG 以 **600 dpi** 导出（Springer Nature 组合图标准），SVG/PDF 中的栅格元素同样按 600 dpi 嵌入。

Main figures are publication-grade English vector SVGs (`*_en.svg`); Chinese twins are also retained. Figures have no overall title, footnote, or numeric callout column. PNG exports are written at **600 dpi** (Springer Nature combination-art standard; ≥ 590 dpi effective at 16 cm print width), and any raster elements inside the SVG/PDF files are embedded at the same 600 dpi.

### 图 1　作者交叉与互引 / Author overlap and directed citation

![overlap_summary](overlap_summary_en.svg)

**图 1.** 2020–2026 年三个领域抽样中的作者与互引交叉。(a) 通讯/末位作者（PI）Venn；(b) 全部作者 Venn（为使唯一的三领域交叉作者可见，重叠区域经放大绘制，面积不与人数成比例）；(c) 论文样本 Venn（三组完全不相交）；(d) **有向**互引率（行引用列，单位 %；对角线为样本内自引覆盖率）。样本：老化 400、化学回收 309、电池 264。PI = 论文标注的通讯作者，若无则取末位作者。互引只相对本三组样本计算，绝对百分比偏低，相对差异更有解释力。

**Figure 1.** Author and citation overlap in the 2020–2026 samples. (a) PI (corresponding, else last) authors; (b) all authors (overlap regions are enlarged so that the single three-way author is visible, and region areas are not proportional to counts); (c) papers (disjoint by construction after exclusive assignment); (d) **directed** citation rates (row cites column, %; diagonal = within-sample self-citation coverage). Samples: aging 400, catalytic 309, battery 264. Cross-citation is computed only against these samples, so absolute rates are downward-biased; contrasts are the meaningful quantity.

### 图 2　方法与研究对象 / Methods and research objects

![method_object_overlap](method_object_overlap_en.svg)

**图 2.** 摘要中的方法与研究对象出现率，及其与 PI/互引交叉的对比。(a) 成对方法余弦、对象余弦、PI 重合率（占较小集合）、互引率（双向平均）；(b) 实验/计算方法出现率（%）；(c) 聚合物家族与物化要素出现率（%）。关键词匹配**只针对重构摘要、不检索标题**（避免与标题筛选的样本构建循环论证）。分母为**有非空摘要**的论文（老化 170/400 = 42.5%，化学回收 172/309 = 55.7%，电池 184/264 = 69.7%）。条目在某领域“出现”的规则：该领域摘要子集中出现率 ≥ 5% 或篇数 ≥ 3。正则词典见 `results/taxonomies.json`。OpenAlex 的 topics/concepts/keywords 未包含在原始缓存中，故未使用。

**Figure 2.** Method and research-object prevalence from abstracts only, contrasted with PI and citation overlap. (a) Pairwise method cosine, object cosine, PI overlap (% of the smaller set), and mean two-way citation rate; (b) experimental/computational method prevalence (%); (c) polymer-family and physicochemical-element prevalence (%). Keyword matching is performed on reconstructed abstracts only (titles are excluded to avoid circularity with title-based corpus selection). Denominator = papers with a non-empty reconstructed OpenAlex abstract (aging 170/400 = 42.5%, catalytic 172/309 = 55.7%, battery 184/264 = 69.7%). An item is “present” in a field if prevalence ≥ 5% or count ≥ 3 on that abstract-available subset. Regex dictionaries: `results/taxonomies.json`. OpenAlex topics/concepts/keywords were not stored in the original API pull and are not used.

### 图 3　期刊分布与重合 / Journal distribution and overlap

![journal_overlap](journal_overlap_en.svg)

**图 3.** 期刊份额与期刊集合重合。(a) 各领域 Top-8 期刊的并集，格子为占该领域样本的百分比（· 表示 < 1%）；第一行 PDS = *Polymer Degradation and Stability*。(b) 成对 Jaccard 与分布余弦，分别在“全部期刊”和“剔除 PDS”两种口径下。PDS 占老化样本 137/400（34.2%）、化学回收样本 85/309（27.5%）、电池样本 0 篇。老化样本把 PDS 2020–2026 全文作为种子源之一，因此计入 PDS 会显著抬高老化–化学回收的分布余弦（0.91 → 剔除后 0.28）；集合 Jaccard 变化很小（0.182 → 0.178），因为 PDS 只是一套期刊里的一本。

**Figure 3.** Journal share and journal-set overlap. (a) Union of each field’s top-8 journals; cells are % of that field’s sample (· = < 1%). Row “PDS” is *Polymer Degradation and Stability*. (b) Pairwise Jaccard and distribution cosine, with and without PDS. PDS accounts for 137/400 aging papers (34.2%) and 85/309 catalytic papers (27.5%), and none of the battery sample. Because the aging collection used a full 2020–2026 PDS list pull as a seed, including PDS inflates the aging–catalytic distribution cosine (0.91 → 0.28 once PDS is removed). Set Jaccard barely moves (0.182 → 0.178): PDS is a single journal.

### 图 4　统一年份期刊影响 / Unified-year journal impact

![journal_impact](journal_impact_en.svg)

**图 4.** 论文级期刊两年影响的分布与分层。(a) OpenAlex `2yr_mean_citedness`（**统一窗口**：2025 年引用 ÷ 该刊 2023–2024 年发文；每刊同一口径）的小提琴 + 箱线 + 抖动点，采用**断轴**：主区 0–32 线性，顶部 36–72 仅容纳极值点（全部 972 个有指标的数据点均保留）。实心 = 全部论文，斜线空心 = 剔除 PDS。灰色/红色淡虚线分别标出 PDS（8.7）与高影响档门槛（≥15）。括号为两两 Mann–Whitney U（全部论文；\*\*\* *p* < 0.001）。(b) 按 <5、5–10、10–15、≥15 分层的论文占比（%）；五根柱顶外侧数字为 ≥15 份额：**1.0% / 1.5% / 19.8% / 27.4% / 58.7%**（老化全部、老化除 PDS、化学回收全部、化学回收除 PDS、电池）。覆盖率：老化 400/400、化学回收 308/309、电池 264/264。化学回收缺 1 篇（*Chem Circularity*，2025–2026 新刊，2023–2024 无发文，分母为空，按缺失处理，不当作 0）。PDS 本身的 OpenAlex 两年值为 8.7。Clarivate JIF 与 Elsevier CiteScore 未获得完整官方公开文件，故不以它们为全样本指标；SCImago 2025「Citations / Doc. (2years)」作为敏感性对照（覆盖 970/973），中位数为 8.2 / 8.5 / 16.7，分层结论一致。

**Figure 4.** Paper-level journal 2-year impact. (a) OpenAlex `2yr_mean_citedness` (**unified window**: 2025 citations ÷ the source’s 2023–2024 works) as violin + box + jitter, with a **broken y-axis**: a linear main panel at 0–32 plus a 36–72 outlier panel that keeps every one of the 972 scored points. Filled = all papers; hatched = excluding PDS. Faint reference lines mark PDS (8.7) and the high-impact threshold (≥15). Brackets: pairwise Mann–Whitney *U* on all papers (\*\*\* *p* < 0.001). (b) Share of papers (%) in impact tiers <5, 5–10, 10–15, ≥15; the five numbers outside the bar tops are the ≥15 shares: **1.0% / 1.5% / 19.8% / 27.4% / 58.7%** (aging all, aging excl. PDS, catalytic all, catalytic excl. PDS, battery). Coverage: aging 400/400, catalytic 308/309, battery 264/264. The one missing catalytic paper is *Chem Circularity* (a 2025–2026 journal with no 2023–2024 works, so the official denominator is empty; treated as missing, not as 0). PDS itself is 8.7 on this metric. Clarivate JIF and Elsevier CiteScore were not obtained as a complete official public file and are not used as the full-sample metric. SCImago 2025 “Citations / Doc. (2years)” is reported as a sensitivity check (970/973 papers; medians 8.2 / 8.5 / 16.7) and supports the same tier contrast.

### 图 5　期刊锚点封面 / Journal-anchor covers

![journal_anchors](journal_anchors_en.svg)

**图 5.** 三排风格化期刊封面（无真实封面版权图），右侧星形徽章为 OpenAlex 两年篇均被引（一位小数）。(a) 与老化样本中 PDS 第 66.875 百分位相同的期刊：PDS 8.7、*Green Chemistry* 10.7、*Advanced Functional Materials* 18.5。(b) 最接近各共同体均值的期刊：分析与应用热解学报 7.6（均值 7.7）、*Green Chemistry* 10.7（均值 11.1）、*Journal of Energy Chemistry* 16.6（均值 15.7）。(c) 剔除 PDS 后的精确中位数期刊：*European Polymer Journal* 6.9、*PNAS* 10.6、*Angewandte Chemie International Edition* 16.6。

**Figure 5.** Three rows of stylized typographic journal covers (no official cover art) with OpenAlex two-year mean citedness seals to one decimal place. (a) Same within-field percentile as the mid-rank of PDS in aging (66.875th): PDS 8.7, *Green Chemistry* 10.7, *Advanced Functional Materials* 18.5. (b) Closest multi-paper journal to each community mean: *Journal of Analytical and Applied Pyrolysis* 7.6 (mean 7.7), *Green Chemistry* 10.7 (mean 11.1), *Journal of Energy Chemistry* 16.6 (mean 15.7). (c) Exact community medians excluding PDS: *European Polymer Journal* 6.9, *PNAS* 10.6, *Angewandte Chemie International Edition* 16.6.

---

## 主要数字 / Key numbers

### 样本与作者 / Samples and authors

| 领域 Field | 论文 Papers | 全部作者 All | 末位 Last | 通讯 Corr. | PI |
|---|---:|---:|---:|---:|---:|
| 传统老化 Aging | 400 | 1,807 | 329 | 427 | 432 |
| 化学回收 Chemical | 309 | 1,690 | 250 | 386 | 392 |
| 电池老化 Battery | 264 | 1,882 | 203 | 408 | 412 |

论文交叉在互斥归派后为 **0 / 0 / 0**，三领域共同论文 **0**。

| 成对 / Pair | 全部作者 All *n* (% smaller, Jaccard) | 末位 Last | PI |
|---|---|---|---|
| 老化 ∩ 化学回收 Aging ∩ Chemical | 29 (1.72%, 0.0084) | 3 (1.20%) | **6 (1.53%, 0.0073)** |
| 老化 ∩ 电池 Aging ∩ Battery | 15 (0.83%, 0.0041) | 2 (0.99%) | **4 (0.97%, 0.0048)** |
| 化学回收 ∩ 电池 Chemical ∩ Battery | 9 (0.53%, 0.0025) | 2 (0.99%) | **3 (0.77%, 0.0037)** |
| 三者 / all three | **1**（已人工核对） | **1** | **0** |

### 互引 / Directed citation（行中至少引用列样本 1 篇的比例）

| 施引 \ 被引 | 老化 Aging | 化学回收 Chemical | 电池 Battery |
|---|---:|---:|---:|
| 老化 Aging | 39.3% | **4.25%** (17/400) | **0.25%** (1/400) |
| 化学回收 Chemical | **9.71%** (30/309) | 80.3% | **3.56%** (11/309) |
| 电池 Battery | **0.00%** (0/264) | **0.38%** (1/264) | 74.6% |

### 方法与对象相似度 / Method and object similarity

分母：有非空重构摘要的论文；关键词匹配只针对摘要、不检索标题（避免与标题筛选的样本构建循环论证）。余弦与加权 Jaccard（Ruzicka）作用在出现率向量上。

| 成对 Pair | 方法余弦 Method cos. | 方法加权 J | 对象余弦 Object cos. | 对象加权 J | 对象集合 J | PI 重合 |
|---|---:|---:|---:|---:|---:|---:|
| 老化–化学回收 | **0.777** | 0.167 | 0.424 | 0.311 | 0.833 | 1.53% |
| 老化–电池 | 0.248 | 0.156 | 0.287 | 0.249 | 0.571 | 0.97% |
| 化学回收–电池 | 0.342 | 0.107 | 0.152 | 0.108 | 0.429 | 0.77% |

三领域共同“出现”的方法（2）：DFT/量子化学、力学测试。至少两领域共享的方法（10）：再加 FTIR、DSC、SEM/TEM/AFM、GC/LC-MS、NMR、TGA、XPS、电化学。

三领域共同对象要素（6）：聚烯烃、聚氨酯/酰胺/酰亚胺、环氧/丙烯酸/PMMA/PAN、交联/凝胶化、自由基/过氧化/氧化、结晶/无定形/Tg/链运动/扩散。至少两领域共享 12 项。

### 期刊 / Journals

独特期刊数：老化 117，化学回收 97，电池 62。三领域共同期刊 **7** 种（含与否 PDS 相同，因 PDS 不在电池样本中）：*Chemical Engineering Journal*, *Polymers*, *ACS Sustainable Chemistry & Engineering*, *Journal of the American Chemical Society*, *Macromolecules*, *Chemical Society Reviews*, *RSC Advances*。

| 成对 Pair | 共享期刊 Shared | Jaccard（全部 / 除 PDS） | 余弦（全部 / 除 PDS） |
|---|---:|---|---|
| 老化–化学回收 | 33 / 32 | 0.182 / 0.178 | **0.906 / 0.277** |
| 老化–电池 | 11 / 11 | 0.065 / 0.066 | 0.023 / 0.088 |
| 化学回收–电池 | 19 / 19 | 0.136 / 0.137 | 0.097 / 0.230 |

### 统一年份期刊影响 / Unified-year journal impact

主指标为 OpenAlex `2yr_mean_citedness`（2025 年引用 / 2023–2024 年发文；[定义](https://help.openalex.org/data/common-attributes/)）。与 Clarivate JIF 的差别：分母计入除同行评议以外的全部文献，而不限于 article/review。来源级 `counts_by_year.cited_by_count` 不能还原该窗口（它统计的是该年对**任意发表年**论文的引用），故不用它充当影响因子。每篇论文继承其所在期刊的该值。

The primary metric is OpenAlex `2yr_mean_citedness` (2025 citations to 2023–2024 works). Unlike Clarivate JIF, the denominator includes every work except peer reviews. Source-level `counts_by_year` cannot reconstruct this window and is not used as an impact factor. Each paper inherits its journal’s value.

| 口径 Scope | 领域 Field | *n*（有指标/样本） | 中位数 Median | IQR (Q25–Q75) | 均值±SD Mean±SD | ≥10 % | ≥15 % |
|---|---|---:|---:|---:|---:|---:|---:|
| 全部 All | 老化 Aging | 400/400 | **8.7** | 5.5–8.7 | 7.7 ± 3.9 | 10.8 | **1.0** |
| 全部 All | 化学回收 Chemical | 308/309 | **8.7** | 7.9–13.1 | 11.1 ± 7.2 | 36.4 | **19.8** |
| 全部 All | 电池 Battery | 264/264 | **16.6** | 9.2–19.3 | 15.7 ± 6.9 | 70.8 | **58.7** |
| 除 PDS Excl. PDS | 老化 Aging | 263/263 | 6.9 | 4.6–8.5 | 7.2 ± 4.8 | 16.3 | 1.5 |
| 除 PDS Excl. PDS | 化学回收 Chemical | 223/224 | 10.6 | 6.2–16.6 | 12.1 ± 8.2 | 50.2 | 27.4 |
| 除 PDS Excl. PDS | 电池 Battery | 264/264 | 16.6 | 9.2–19.3 | 15.7 ± 6.9 | 70.8 | 58.7 |

分层占比（全部论文，%）：老化 <5 / 5–10 / 10–15 / ≥15 = 22.0 / 67.3 / 9.8 / 1.0；化学回收 10.7 / 52.9 / 16.6 / 19.8；电池 4.2 / 25.0 / 12.1 / 58.7。

Mann–Whitney *U*（双侧，全部论文）：老化 vs 化学回收 *U* = 41,266，*p* = 1.91×10⁻¹⁴；老化 vs 电池 *U* = 16,376，*p* = 1.10×10⁻⁵¹；化学回收 vs 电池 *U* = 24,111，*p* = 4.01×10⁻¹⁷。剔除 PDS 后仍均为 *p* ≤ 1.01×10⁻¹⁰。

SCImago Journal & Country Rank 2025「Citations / Doc. (2years)」敏感性（覆盖 970/973 = 99.7%；**不是** Elsevier CiteScore，也**不是** Clarivate JIF）：全部论文中位数 8.2 / 8.5 / 16.7，≥15 占比 1.0% / 19.6% / 59.1%。3 种期刊无 SCImago 匹配（*Chem Circularity*、*SusMat*、德文版 *Angewandte Chemie*，各 1 篇化学回收论文）。Clarivate JIF 与 Elsevier CiteScore 没有完整官方公开文件，未填入任何估计值。

**稳健性 / Robustness（同刊论文共享同一期刊指标，非独立）。** `analyze_journal_impact.py` 另做两项检验，输出到 `results/journal_impact_robustness.csv` 与 `results/summary.json`（`journal_impact.robustness`）：(1) **期刊级去重** Mann–Whitney *U*（每个领域内每种期刊只计一次）及 Vargha–Delaney *A*；(2) **期刊聚类 bootstrap**（种子 42，*B* = 10,000，在领域内对期刊有放回抽样，按该刊在该领域的论文数加权），给出论文加权中位数/均值的 95% 百分位 CI、两两差值及双侧 bootstrap *p*（最小可分辨 ≈ 2.0×10⁻⁴）。OpenAlex、全部期刊：期刊级 *p* = 5.56×10⁻⁴（老化 vs 化学回收）、5.06×10⁻⁸（老化 vs 电池）、3.11×10⁻²（化学回收 vs 电池）；聚类 bootstrap 均值差的 95% CI 均不含 0，但老化 vs 化学回收的**中位数**差在计入 PDS 时为 0（两组中位数都落在 PDS 的 8.7），剔除 PDS 后为 −3.7（95% CI −7.2 至 −0.6）。

Two robustness checks address the non-independence of papers that inherit one journal value: journal-level (deduplicated) Mann–Whitney *U* with Vargha–Delaney *A*, and a journal-clustered bootstrap (seed 42, *B* = 10,000, journals resampled with replacement within each field and weighted by their paper counts) giving 95% percentile CIs for paper-weighted medians/means, pairwise differences and two-sided bootstrap *p*-values. Outputs: `results/journal_impact_robustness.csv` and `summary.json → journal_impact.robustness`. All aging–battery and catalytic–battery contrasts remain significant (journal-level *p* < 0.032; bootstrap *p* < 0.043); the aging–catalytic *median* difference is 0 when PDS is included (both medians sit at PDS = 8.7) and −3.7 (95% CI −7.2 to −0.6) without PDS, while the mean differences exclude 0 in every specification.

**联合期刊聚类 bootstrap / Joint journal-clustered bootstrap（v3，正文报告）.** 在三领域期刊并集（OpenAlex 全部 219 种，除 PDS 218 种）上有放回抽样期刊，每个被抽中的期刊同时携带其在三个领域的论文数（种子 42，*B* = 10,000），从而保留共享期刊（尤其 PDS）带来的相关性。OpenAlex、全部论文：均值差 老化−化学回收 −3.5（95% CI −6.5 至 −1.7），老化−电池 −8.0（−10.5 至 −5.4），化学回收−电池 −4.6（−7.1 至 −1.2）；中位数差 老化−电池与化学回收−电池均为 −7.9（*p*<sub>boot</sub> = 0.0008 / 0.0132），老化−化学回收为 0.0（−6.1 至 0.0，*p*<sub>boot</sub> = 0.8869），剔除 PDS 后为 −3.7（−7.2 至 −0.6，*p*<sub>boot</sub> = 0.0036）。结果行为 `journal_impact_robustness.csv` 中 `analysis = joint_cluster_bootstrap[_difference]`。

A joint journal-clustered bootstrap resamples journals from the union of all three communities (219 journals; 218 excluding PDS), each resampled journal carrying its paper counts in every community simultaneously. Every mean difference excludes 0; the aging–catalytic median difference is 0.0 (95% CI −6.1 to 0.0) with PDS and −3.7 (−7.2 to −0.6) without it.

---

## v3 敏感性分析 / v3 sensitivity analyses (`analyze_sensitivity.py`)

全部由 `reproduce_offline.py` 离线生成（零网络、输出逐字节可复现），汇总于 `results/summary.json → sensitivity_v3`。All outputs are generated offline by `reproduce_offline.py` and are byte-for-byte deterministic.

| 分析 Analysis | 关键结果 Key result | 输出 Output |
|---|---|---|
| 相似度分解 Similarity decomposition（摘要报告出现率 abstract-reported prevalence） | 老化–化学回收：全部方法余弦 0.777 → 剔除力学测试 0.566（力学测试占方法点积 64.1%）；聚合物家族 0.859（集合 Jaccard 1.000）；物化过程 0.204；全部对象 0.424 / Aging–catalytic: methods 0.777 → 0.566 without mechanical testing (64.1% of the dot product); polymer families 0.859; physicochemical processes 0.204 | `similarity_decomposition.csv` |
| 引用广度 vs 强度 Citation breadth vs intensity | 化学回收→老化 广度 9.71%、50 条引用、1.67 条/施引论文；老化→化学回收 广度 4.25%、67 条引用、3.94 条/施引论文 / catalytic→aging broader, aging→catalytic more intense | `citation_breadth_intensity.csv` |
| 严格电池聚合物老化子集 Strict battery subset | 84/264 篇；中位数 16.6，≥15 占 53.6%；vs 老化 *p* = 3.19×10⁻¹⁷，vs 化学回收 *p* = 6.05×10⁻⁶；与老化/化学回收互引均为 0 | `sensitivity_battery_strict.csv` |
| 老化–回收边界审计 Aging–recycling boundary audit | 43 篇被正则标记并人工分类（B 14 / M 12 / N 17）；剔除 B 后中位数仍 8.7，vs 化学回收 *p* = 4.22×10⁻¹⁴；老化→化学回收广度 4.25% → 2.59%，化学回收→老化 9.71% → 6.80% | `aging_recycling_boundary_audit.csv`, `sensitivity_aging_boundary.csv` |
| 摘要可得性偏差 Abstract-availability bias | 老化：有摘要论文的期刊值中位数 6.9 vs 无摘要 8.7（*p* = 2.01×10⁻¹⁵），PDS 占比 10.0% vs 52.2%；化学回收与电池无差异 | `abstract_availability_bias.csv` |
| 文献类型 Article/review split | 综述 6 / 33 / 18 篇；仅论文中位数 8.7 / 8.7 / 16.6，三组两两 *p* ≤ 2.28×10⁻¹⁴ | `article_review_split.csv` |
| 配对化学机理案例 Paired case studies | 5 对（同一聚合物、同一降解途径、不同应用标签）；每对中老化论文所在期刊值均更低；4 对互不引用，1 对单向引用 | `case_studies.csv`, `case_studies_crossref.json` |

---

## 方法 / Methods

年份 2020–2026，文献类型 `article|review`。样本在标题规则过滤后按 OpenAlex `cited_by_count` 排序，老化取前 400，其余取全部通过过滤的记录（化学回收 309，电池 264）。互斥归派后论文不相交。

**传统老化 / Aging.** (i) 旗舰期刊 *Polymer Degradation and Stability*（ISSN 0141-3910）2020–2026 全部 article/review 的 OpenAlex list 拉取（2,831 篇）；(ii) 短词组 `title.search` 并集：

- `aging_or1`（完整，1,730 篇）：`"thermo-oxidative" OR "thermal-oxidative" OR "thermooxidative" OR "polymer aging" OR "polymer ageing"`
- `aging_or2`（预算截断，2,136 篇中的前 1,000）：`"accelerated weathering" OR "photo-oxidative" OR "photo-oxidation" OR "oxidative degradation" OR "UV aging"`

标题须同时含聚合物词与老化词，且 **aging/ageing 带词边界**（避免 *packaging* / *imaging* / *Managing* 误中）。剔除环境毒理、化学回收与电池组件标题。sanity check：400 篇中 137 篇（34.2%）来自 PDS；仅 5.5% 的标题含 microplastic。

**化学回收 / Chemical recycling (file key `catalytic`).** 在已缓存的 OpenAlex 集合中用标题词组找种子，再做一步反向共引雪球（被 ≥2 篇种子引用的文献，经 OpenAlex list-by-id 补全）。保留标题同时含化学回收/化学回收解聚/upcycling/氢解/醇解等词与聚合物/塑料词的 2020–2026 article/review。

**电池老化 / Battery.** OpenAlex 题名摘要抽样（800 篇）及 Europe PMC DOI 补全。保留**标题**同时含聚合物组件（polymer electrolyte / binder / separator 等）与电池语境、并排除燃料电池/电解池的论文。这是“电池中的聚合物组件”共同体（稳定、界面、循环寿命）；标题很少出现 aging 一词本身。

共享的无密钥 OpenAlex *search* 预算在采集中多次耗尽，因此化学回收样本采用种子+雪球而非完整词组检索；老化的 `aging_or2` 被截断。期刊 list 与 list-by-id 仍可用。雪球会略偏向已被种子引用的文献。

方法/对象检测**只对重构摘要**（`abstract_inverted_index`）做关键词匹配，**不检索标题**，以免与标题筛选的样本构建循环论证。完整正则见 `results/taxonomies.json`（避免裸用 PE/PP/PS/MD/CV/AI/TG 等易误伤模式）。

**期刊影响 / Journal impact.** 对样本中全部 220 种 ISSN-L（覆盖 973/973 篇）按 OpenAlex Sources 的 ISSN 列表过滤拉取 `summary_stats.2yr_mean_citedness`、`h_index` 与 `counts_by_year`（list filter，非 search），缓存于 `results/openalex_sources.json`。2026 年该指标的窗口是 2025 年引用 ÷ 2023–2024 年发文，每年 1 月 1 日滚动，因此全部期刊同一口径。若某刊 2023–2024 年发文为 0，则该值在数学上无定义（本样本仅 *Chem Circularity*），按缺失处理。SCImago 2025 排名表用于 SJR 与 Citations/Doc. (2years)；因 scimagojr.com 的 `out=xls` 接口在本环境被 Cloudflare 拦截，完整官方格式文件取自 University of KwaZulu-Natal 研究库镜像（2026-05-19），并以 scimagojr.com 当时公布的三种哨兵期刊交叉核对：*Ca-A Cancer Journal for Clinicians* 第 1 名 SJR 104.065、cites/doc 285.55；*Nature Reviews Molecular Cell Biology* 第 2 名 SJR 35.568、45.22；*Nature* 第 20 名 SJR 19.713、18.62，数值完全一致。镜像中 ISSN 前导零被去掉，匹配前已按 8 位补回。匹配结果见 `results/scimago_2025_matched.csv`（217/220 刊，970/973 篇）。

---

## 三领域共同作者的人工核对 / Verification of the 3-way author

原始 OpenAlex `author.id` 计数与人工核对结果**相同**：全部作者 1、末位作者 1、PI 0。

该 ID [`A5100711346`](https://openalex.org/A5100711346) 在三组样本的全部 13 篇论文（老化 5、化学回收 6、电池 2）中，署名均为 **Yu-Zhong Wang（王玉忠），四川大学化学学院 / 高分子材料工程国家重点实验室，ORCID [0000-0001-8694-4106](https://orcid.org/0000-0001-8694-4106)**。两篇电池论文（DOI [10.1016/j.jechem.2021.05.027](https://doi.org/10.1016/j.jechem.2021.05.027)、[10.1016/j.ensm.2022.08.044](https://doi.org/10.1016/j.ensm.2022.08.044)）的 Crossref 作者表一致；王玉忠为末位但**非通讯**（通讯为王秀丽、吴刚），故计入三领域共同末位/全部作者，而不计入三领域共同 PI。

OpenAlex 个人主页把 `"Wei Yang"` 列为别名、并观察到额外 ORCID。这是主页质量问题，**未出现在本样本的 13 篇论文上**。13 个成对 PI 重叠 ID 亦按姓名/ORCID/单位核对，无一名冲突。详情：`results/verification_3way_author.md`。

---

## 如何重复 / Reproducing

需要 Python 3.11+。原始 OpenAlex JSON 缓存（约 124 MB）位于 `data/`，默认不纳入 git（见 `.gitignore`）。**一条命令、零网络请求**即可从冻结快照重建全部统计与图 1–5：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python reproduce_offline.py
```

全部脚本以 `Path(__file__).resolve().parent` 定位仓库根目录，克隆到任意目录均可直接运行，无需修改路径。All scripts locate the repository via `Path(__file__).resolve().parent`; no path editing is needed.

`reproduce_offline.py` 读取 `snapshot/works_{aging,catalytic,battery}.jsonl`（973 篇，含作者、参考文献与倒排摘要），以及已缓存的 `results/openalex_sources.json` 与 `results/scimago_2025_matched.csv`，不调用 OpenAlex 或其他网络接口。若要重新拉取期刊两年指标，才运行 `analyze_journal_impact.py --fetch`。

若要从缓存或 API 重建样本列表，运行 `analyze_overlap.py`（可能消耗 OpenAlex 配额；无密钥的共享 search 预算很容易用尽）。

---

## 许可 / License

本仓库以 [MIT License](LICENSE) 发布。Copyright (c) 2026 Xiangze Meng.

This repository is released under the [MIT License](LICENSE). Copyright (c) 2026 Xiangze Meng.

---

## 引用 / Citation

Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. *arXiv*. https://doi.org/10.48550/arXiv.2205.01833

SCImago. (2025). *SJR — SCImago Journal & Country Rank*. Retrieved from https://www.scimagojr.com

---

## 仓库文件 / Repository files

| 路径 Path | 说明 |
|---|---|
| `overlap_summary.png` `.pdf` `_en.*` | 图 1 作者 Venn + 有向互引 |
| `method_object_overlap.png` `.pdf` `.svg` `_en.*` | 图 2 方法/对象 |
| `journal_overlap.png` `.pdf` `.svg` `_en.*` | 图 3 期刊份额与重合 |
| `journal_impact.png` `.pdf` `.svg` `_en.*` | 图 4 统一年份期刊影响（分布与分层） |
| `journal_anchors.png` `.pdf` `.svg` `_en.*` | 图 5 期刊锚点封面示意图（同分位、均值、除 PDS 中位数） |
| `analyze_overlap.py` | 样本构建、作者/互引、图 1 |
| `analyze_methods_objects.py` | 方法/对象分析与图 2 |
| `analyze_journals.py` | 期刊分析与图 3 |
| `analyze_journal_impact.py` | 统一年份期刊影响与图 4–5 |
| `analyze_sensitivity.py` | v3 敏感性分析：相似度分解、引用广度/强度、严格电池子集、边界审计、摘要偏差、文献类型、配对案例 |
| `reproduce_offline.py` | 离线一键重建全部统计、敏感性表与图 1–5 |
| `journal_style.py` | 统一的期刊风绘图样式 |
| `snapshot/works_*.jsonl` | 973 篇冻结快照（离线复现用） |
| `results/summary.json` | 全部汇总指标 |
| `results/openalex_sources.json` | 220 种期刊的 OpenAlex Sources 缓存 |
| `results/scimago_2025_matched.csv` | SCImago 2025 匹配子集（217 刊） |
| `results/journal_impact_by_journal.csv` | 刊级两年影响与 SCImago 对照 |
| `results/journal_impact_summary.csv` | 领域级中位数/IQR/分层与 Mann–Whitney |
| `results/journal_impact_robustness.csv` | 期刊级去重 Mann–Whitney、独立与联合期刊聚类 bootstrap（seed 42, B = 10,000）/ journal-level, independent and joint clustered-bootstrap robustness |
| `results/similarity_decomposition.csv` / `citation_breadth_intensity.csv` | 相似度分解；引用广度与强度 |
| `results/sensitivity_battery_strict.csv` / `aging_recycling_boundary_audit.csv` / `sensitivity_aging_boundary.csv` | 严格电池子集；边界论文审计与敏感性 |
| `results/abstract_availability_bias.csv` / `article_review_split.csv` | 摘要可得性偏差；文献类型 |
| `results/case_studies.csv` / `case_studies_crossref.json` | 配对案例及 Crossref 核对记录 |
| `results/works_{aging,catalytic,battery}.csv` | 三组样本 |
| `results/author_ids.json` | 作者 ID 集合 |
| `results/author_overlap_*.csv` / `cross_citation.csv` | 作者交叉与互引表 |
| `results/method_*.csv` / `object_element_*.csv` / `taxonomies.json` | 方法/对象出现率、交叉与词典 |
| `results/journal_overlap.csv` / `journal_top.csv` | 期刊交叉与 Top 期刊 |
| `results/sample_titles_*.txt` | 标题抽查 |
| `results/verification_3way_author.md` | 三领域作者人工核对 |
| `LICENSE` | MIT License（Copyright (c) 2026 Xiangze Meng） |
| `requirements.txt` | Python 依赖 |
| `data/` | 原始 API 缓存（git 忽略，约 124 MB） |
