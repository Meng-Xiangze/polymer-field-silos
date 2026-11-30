# 三个相邻高分子领域的作者交叉、方法/对象相似与期刊分布（2020–2026）

# Author overlap, method/object similarity, and journal distributions across three adjacent polymer fields (2020–2026)

传统高分子老化与降解、高分子催化降解/化学回收、聚合物电池老化，共用同一套物理化学底座，却常常互相“装看不见”。本仓库给出一套可重复的 OpenAlex 抽样分析：作者与互引交叉很低，但表征/计算方法与部分研究对象明显共享。

Traditional polymer aging & degradation, catalytic polymer degradation / chemical recycling, and polymer-battery aging share a common physicochemical base, yet often treat one another as distant neighbours. This repository is a reproducible OpenAlex sampling study: **author and citation overlap is tiny**, while **characterization/computation methods—and some research objects—are substantially shared**.

数据来源 / Source: [OpenAlex](https://openalex.org) Works API。作者消歧使用 OpenAlex `author.id`。

---

## 要点 / Highlights

- **论文样本完全不相交**（400 / 309 / 264 篇），见 `overlap_summary.png` 图 c。
- **PI（通讯作者，缺省则末位作者）两两重合仅约 1%**（6 / 4 / 3 人；三领域共同 PI = 0）。全部作者两两重合亦低于 2%；三领域共同作者经人工核对后仍为 **1 人**（四川大学王玉忠）。
- **互引是有方向的**：催化 → 老化 9.7%，老化 → 催化 4.2%；电池几乎不引另外两领域（0.0% / 0.4%）。对角线是样本内自引覆盖率。
- **方法向量**：老化–催化余弦 **0.78**（同一套 FTIR / 力学 / 显微 / TGA 工具箱），但电池以电化学为主（84%），与另外两领域的方法余弦降至 0.25–0.34。
- **研究对象**：三领域共享 6 类要素（聚烯烃、交联、自由基/氧化、结晶/Tg/扩散等）；老化以氧化（73%）为主，催化以聚烯烃/聚酯 + 水解解聚（各约 44%）为主，电池以界面/SEI（60%）和 PEO/PEG（26%）为主。
- **期刊**：老化与催化的期刊分布余弦在计入 *Polymer Degradation and Stability*（PDS）时高达 **0.91**，**剔除 PDS 后降至 0.28**。PDS 是老化样本的显式种子来源（见方法），必须单独报告。

Papers in the three samples are **completely disjoint**. PI overlap is **~1%**. Method-profile cosine is **high for aging vs. catalytic (0.78)** and lower once batteries (electrochemistry-dominated) enter. Journal-distribution cosine between aging and catalytic is **0.91 including PDS, 0.28 excluding PDS**.

---

## 图 / Figures

主图为英文出版级矢量图（`*_en.svg`）；同目录保留中文对照版。图中不含总标题、脚注或数字 KPI 栏；方法细节见本说明。

Main figures are publication-grade English vector SVGs (`*_en.svg`); Chinese twins are also retained. Figures have no overall title, footnote, or numeric callout column.

### 图 1　作者交叉与互引 / Author overlap and directed citation

![overlap_summary](overlap_summary_en.svg)

**图 1.** 2020–2026 年三个领域抽样中的作者与互引交叉。(a) 通讯/末位作者（PI）Venn；(b) 全部作者 Venn；(c) 论文样本 Venn（三组完全不相交）；(d) **有向**互引率（行引用列，单位 %；对角线为样本内自引覆盖率）。样本：老化 400、催化 309、电池 264。PI = 论文标注的通讯作者，若无则取末位作者。互引只相对本三组样本计算，绝对百分比偏低，相对差异更有解释力。

**Figure 1.** Author and citation overlap in the 2020–2026 samples. (a) PI (corresponding, else last) authors; (b) all authors; (c) papers (disjoint by construction after exclusive assignment); (d) **directed** citation rates (row cites column, %; diagonal = within-sample self-citation coverage). Samples: aging 400, catalytic 309, battery 264. Cross-citation is computed only against these samples, so absolute rates are downward-biased; contrasts are the meaningful quantity.

### 图 2　方法与研究对象 / Methods and research objects

![method_object_overlap](method_object_overlap_en.svg)

**图 2.** 题名+摘要中的方法与研究对象出现率，及其与 PI/互引交叉的对比。(a) 成对方法余弦、对象余弦、PI 重合率（占较小集合）、互引率（双向平均）；(b) 实验/计算方法出现率（%）；(c) 聚合物家族与物化要素出现率（%）。分母为**有非空摘要**的论文（老化 170/400 = 42.5%，催化 172/309 = 55.7%，电池 184/264 = 69.7%）。条目在某领域“出现”的规则：该领域摘要子集中出现率 ≥ 5% 或篇数 ≥ 3。正则词典见 `results/taxonomies.json`。OpenAlex 的 topics/concepts/keywords 未包含在原始缓存中，故未使用。

**Figure 2.** Method and research-object prevalence from title+abstract, contrasted with PI and citation overlap. (a) Pairwise method cosine, object cosine, PI overlap (% of the smaller set), and mean two-way citation rate; (b) experimental/computational method prevalence (%); (c) polymer-family and physicochemical-element prevalence (%). Denominator = papers with a non-empty reconstructed OpenAlex abstract (aging 170/400 = 42.5%, catalytic 172/309 = 55.7%, battery 184/264 = 69.7%). An item is “present” in a field if prevalence ≥ 5% or count ≥ 3 on that abstract-available subset. Regex dictionaries: `results/taxonomies.json`. OpenAlex topics/concepts/keywords were not stored in the original API pull and are not used.

### 图 3　期刊分布与重合 / Journal distribution and overlap

![journal_overlap](journal_overlap_en.svg)

**图 3.** 期刊份额与期刊集合重合。(a) 各领域 Top-8 期刊的并集，格子为占该领域样本的百分比（· 表示 < 1%）；第一行 PDS = *Polymer Degradation and Stability*。(b) 成对 Jaccard 与分布余弦，分别在“全部期刊”和“剔除 PDS”两种口径下。PDS 占老化样本 137/400（34.2%）、催化样本 85/309（27.5%）、电池样本 0 篇。老化样本把 PDS 2020–2026 全文作为种子源之一，因此计入 PDS 会显著抬高老化–催化的分布余弦（0.91 → 剔除后 0.28）；集合 Jaccard 变化很小（0.182 → 0.178），因为 PDS 只是一套期刊里的一本。

**Figure 3.** Journal share and journal-set overlap. (a) Union of each field’s top-8 journals; cells are % of that field’s sample (· = < 1%). Row “PDS” is *Polymer Degradation and Stability*. (b) Pairwise Jaccard and distribution cosine, with and without PDS. PDS accounts for 137/400 aging papers (34.2%) and 85/309 catalytic papers (27.5%), and none of the battery sample. Because the aging collection used a full 2020–2026 PDS list pull as a seed, including PDS inflates the aging–catalytic distribution cosine (0.91 → 0.28 once PDS is removed). Set Jaccard barely moves (0.182 → 0.178): PDS is a single journal.

---

## 主要数字 / Key numbers

### 样本与作者 / Samples and authors

| 领域 Field | 论文 Papers | 全部作者 All | 末位 Last | 通讯 Corr. | PI |
|---|---:|---:|---:|---:|---:|
| 传统老化 Aging | 400 | 1,807 | 329 | 427 | 432 |
| 催化回收 Catalytic | 309 | 1,690 | 250 | 386 | 392 |
| 电池老化 Battery | 264 | 1,882 | 203 | 408 | 412 |

论文交叉在互斥归派后为 **0 / 0 / 0**，三领域共同论文 **0**。

| 成对 / Pair | 全部作者 All *n* (% smaller, Jaccard) | 末位 Last | PI |
|---|---|---|---|
| 老化 ∩ 催化 Aging ∩ Catalytic | 29 (1.72%, 0.0084) | 3 (1.20%) | **6 (1.53%, 0.0073)** |
| 老化 ∩ 电池 Aging ∩ Battery | 15 (0.83%, 0.0041) | 2 (0.99%) | **4 (0.97%, 0.0048)** |
| 催化 ∩ 电池 Catalytic ∩ Battery | 9 (0.53%, 0.0025) | 2 (0.99%) | **3 (0.77%, 0.0037)** |
| 三者 / all three | **1**（已人工核对） | **1** | **0** |

### 互引 / Directed citation（行中至少引用列样本 1 篇的比例）

| 施引 \ 被引 | 老化 Aging | 催化 Catalytic | 电池 Battery |
|---|---:|---:|---:|
| 老化 Aging | 39.3% | **4.25%** (17/400) | **0.25%** (1/400) |
| 催化 Catalytic | **9.71%** (30/309) | 80.3% | **3.56%** (11/309) |
| 电池 Battery | **0.00%** (0/264) | **0.38%** (1/264) | 74.6% |

### 方法与对象相似度 / Method and object similarity

分母：有摘要的论文。余弦与加权 Jaccard（Ruzicka）作用在出现率向量上。

| 成对 Pair | 方法余弦 Method cos. | 方法加权 J | 对象余弦 Object cos. | 对象加权 J | 对象集合 J | PI 重合 |
|---|---:|---:|---:|---:|---:|---:|
| 老化–催化 | **0.776** | 0.169 | 0.385 | 0.293 | 0.833 | 1.53% |
| 老化–电池 | 0.246 | 0.154 | 0.274 | 0.252 | 0.571 | 0.97% |
| 催化–电池 | 0.339 | 0.110 | 0.152 | 0.106 | 0.429 | 0.77% |

三领域共同“出现”的方法（2）：DFT/量子化学、力学测试。至少两领域共享的方法（10）：再加 FTIR、DSC、SEM/TEM/AFM、GC/LC-MS、NMR、TGA、XPS、电化学。

三领域共同对象要素（6）：聚烯烃、聚氨酯/酰胺/酰亚胺、环氧/丙烯酸/PMMA/PAN、交联/凝胶化、自由基/过氧化/氧化、结晶/无定形/Tg/链运动/扩散。至少两领域共享 12 项。

### 期刊 / Journals

独特期刊数：老化 117，催化 97，电池 62。三领域共同期刊 **7** 种（含与否 PDS 相同，因 PDS 不在电池样本中）：*Chemical Engineering Journal*, *Polymers*, *ACS Sustainable Chemistry & Engineering*, *Journal of the American Chemical Society*, *Macromolecules*, *Chemical Society Reviews*, *RSC Advances*。

| 成对 Pair | 共享期刊 Shared | Jaccard（全部 / 除 PDS） | 余弦（全部 / 除 PDS） |
|---|---:|---|---|
| 老化–催化 | 33 / 32 | 0.182 / 0.178 | **0.906 / 0.277** |
| 老化–电池 | 11 / 11 | 0.065 / 0.066 | 0.023 / 0.088 |
| 催化–电池 | 19 / 19 | 0.136 / 0.137 | 0.097 / 0.230 |

---

## 方法 / Methods

年份 2020–2026，文献类型 `article|review`。样本在标题规则过滤后按 OpenAlex `cited_by_count` 排序，老化取前 400，其余取全部通过过滤的记录（催化 309，电池 264）。互斥归派后论文不相交。

**传统老化 / Aging.** (i) 旗舰期刊 *Polymer Degradation and Stability*（ISSN 0141-3910）2020–2026 全部 article/review 的 OpenAlex list 拉取（2,831 篇）；(ii) 短词组 `title.search` 并集：

- `aging_or1`（完整，1,730 篇）：`"thermo-oxidative" OR "thermal-oxidative" OR "thermooxidative" OR "polymer aging" OR "polymer ageing"`
- `aging_or2`（预算截断，2,136 篇中的前 1,000）：`"accelerated weathering" OR "photo-oxidative" OR "photo-oxidation" OR "oxidative degradation" OR "UV aging"`

标题须同时含聚合物词与老化词，且 **aging/ageing 带词边界**（避免 *packaging* / *imaging* / *Managing* 误中）。剔除环境毒理、催化回收与电池组件标题。sanity check：400 篇中 137 篇（34.2%）来自 PDS；仅 5.5% 的标题含 microplastic。

**催化回收 / Catalytic.** 在已缓存的 OpenAlex 集合中用标题词组找种子，再做一步反向共引雪球（被 ≥2 篇种子引用的文献，经 OpenAlex list-by-id 补全）。保留标题同时含化学回收/催化解聚/upcycling/氢解/醇解等词与聚合物/塑料词的 2020–2026 article/review。

**电池老化 / Battery.** OpenAlex 题名摘要抽样（800 篇）及 Europe PMC DOI 补全。保留**标题**同时含聚合物组件（polymer electrolyte / binder / separator 等）与电池语境、并排除燃料电池/电解池的论文。这是“电池中的聚合物组件”共同体（稳定、界面、循环寿命）；标题很少出现 aging 一词本身。

共享的无密钥 OpenAlex *search* 预算在采集中多次耗尽，因此催化样本采用种子+雪球而非完整词组检索；老化的 `aging_or2` 被截断。期刊 list 与 list-by-id 仍可用。雪球会略偏向已被种子引用的文献。

方法/对象检测只用**标题 + 重构摘要**（`abstract_inverted_index`）。完整正则见 `results/taxonomies.json`（避免裸用 PE/PP/PS/MD/CV/AI/TG 等易误伤模式）。

---

## 三领域共同作者的人工核对 / Verification of the 3-way author

原始 OpenAlex `author.id` 计数与人工核对结果**相同**：全部作者 1、末位作者 1、PI 0。

该 ID [`A5100711346`](https://openalex.org/A5100711346) 在三组样本的全部 13 篇论文（老化 5、催化 6、电池 2）中，署名均为 **Yu-Zhong Wang（王玉忠），四川大学化学学院 / 高分子材料工程国家重点实验室，ORCID [0000-0001-8694-4106](https://orcid.org/0000-0001-8694-4106)**。两篇电池论文（DOI [10.1016/j.jechem.2021.05.027](https://doi.org/10.1016/j.jechem.2021.05.027)、[10.1016/j.ensm.2022.08.044](https://doi.org/10.1016/j.ensm.2022.08.044)）的 Crossref 作者表一致；王玉忠为末位但**非通讯**（通讯为王秀丽、吴刚），故计入三领域共同末位/全部作者，而不计入三领域共同 PI。

OpenAlex 个人主页把 `"Wei Yang"` 列为别名、并观察到额外 ORCID。这是主页质量问题，**未出现在本样本的 13 篇论文上**。13 个成对 PI 重叠 ID 亦按姓名/ORCID/单位核对，无一名冲突。详情：`results/verification_3way_author.md`。

---

## 如何重复 / Reproducing

需要 Python 3.11+。原始 OpenAlex JSON 缓存（约 124 MB）位于 `data/`，默认不纳入 git（见 `.gitignore`）。**不重新拉取 API 即可重复统计与出图**，因为 `results/works_*.csv` 与 `results/author_ids.json` 已足够：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analyze_methods_objects.py
.venv/bin/python analyze_journals.py
.venv/bin/python -c "
import json
from pathlib import Path
import analyze_overlap as ao
s = json.loads(Path('results/summary.json').read_text())
s['authors'] = json.loads(Path('results/author_ids.json').read_text())
ao.plot_summary(s, ao.CHART, english=False)
ao.plot_summary(s, Path('overlap_summary_en.png'), english=True)
"
```

若要从缓存或 API 重建样本列表，运行 `analyze_overlap.py`（可能消耗 OpenAlex 配额；无密钥的共享 search 预算很容易用尽）。

---

## 引用 / Citation

Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. *arXiv*. https://doi.org/10.48550/arXiv.2205.01833

---

## 仓库文件 / Repository files

| 路径 Path | 说明 |
|---|---|
| `overlap_summary.png` `.pdf` `_en.*` | 图 1 作者 Venn + 有向互引 |
| `method_object_overlap.png` `.pdf` `_en.*` | 图 2 方法/对象 |
| `journal_overlap.png` `.pdf` `_en.*` | 图 3 期刊 |
| `analyze_overlap.py` | 样本构建、作者/互引、图 1 |
| `analyze_methods_objects.py` | 方法/对象分析与图 2 |
| `analyze_journals.py` | 期刊分析与图 3 |
| `journal_style.py` | 统一的期刊风绘图样式 |
| `results/summary.json` | 全部汇总指标 |
| `results/works_{aging,catalytic,battery}.csv` | 三组样本 |
| `results/author_ids.json` | 作者 ID 集合 |
| `results/author_overlap_*.csv` / `cross_citation.csv` | 作者交叉与互引表 |
| `results/method_*.csv` / `object_element_*.csv` / `taxonomies.json` | 方法/对象出现率、交叉与词典 |
| `results/journal_overlap.csv` / `journal_top.csv` | 期刊交叉与 Top 期刊 |
| `results/sample_titles_*.txt` | 标题抽查 |
| `results/verification_3way_author.md` | 三领域作者人工核对 |
| `requirements.txt` | Python 依赖 |
| `data/` | 原始 API 缓存（git 忽略，约 124 MB） |
