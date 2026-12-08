# Global Disaster Analysis | 全球自然灾害多维度分析与 BI 决策支持

[![Python](https://img.shields.io/badge/Python-3.11%2B-1B365D?logo=python&logoColor=white)](src/)
[![Pandas & NumPy](https://img.shields.io/badge/Data-Pandas%20%7C%20NumPy-3B6E9C)](src/analysis.py)
[![Visualization](https://img.shields.io/badge/Viz-Matplotlib%20%7C%20Plotly-2A9D8F)](src/visuals.py)
[![Power BI](https://img.shields.io/badge/BI-Power%20BI%20Star%20Schema-D95F02)](powerbi/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569)](LICENSE)

[English README](README.en.md) · [中文完整报告](reports/case-study.zh-CN.md) · [English Report](reports/case-study.en.md) · [Power BI 看板说明](powerbi/README.md)

**面向 1970—2020 年全球自然灾害历史记录的端到端数据分析作品集：涵盖自动化数据校验、缺失值治理、帕累托尾部风险建模、出版级统一可视化及 Power BI 星型模型交付。**

![高管总览仪表盘预览](reports/figures/00_executive_dashboard.png)

---

## 项目亮点与业务价值

自然灾害数据往往同时受到**真实灾害发生**与**历史报告覆盖不均**的双重影响。本项目独立构建了一套可复现、可审计的端到端分析管线，重点解决三个核心问题：

1. **时空与灾种分布：** 51 年间全球国家级灾害记录在不同年份、日历月、大洲及灾害类型中如何演进？
2. **经济损失尾部集中度：** 极少数巨灾记录贡献了多大比例的已报告经济损失？
3. **数据完整性与 BI 落地：** 超过六成的经济损失缺失如何约束结论？如何将清洗后的星型模型表平滑对接到 Power BI 看板中？

---

## 端到端分析架构

```mermaid
flowchart LR
    A["Raw CSV<br/>1970-2021_DISASTERS.csv<br/>14,644 rows × 47 cols"] --> B["Python ETL & QA<br/>src/analysis.py<br/>Schema/ISO/缺失值门禁"]
    B --> C["统计建模与汇总<br/>reports/tables/*.csv<br/>summary.json"]
    B --> D["统一视觉规范出图<br/>src/visuals.py<br/>9 张 PNG + 交互 HTML"]
    B --> E["Power BI 星型模型导出<br/>src/bi_export.py<br/>reports/bi/*.csv"]
    C --> F["中英文分析报告<br/>case-study.zh-CN.md<br/>case-study.en.md"]
    E --> G["Power BI 看板<br/>powerbi/README.md<br/>高管总览与多维筛选"]
```

---

## 核心发现一览（1970—2020）

统一锁定 **1970—2020 年**作为分析窗口，包含 **14,329 条国家级灾害影响记录**（对应 **12,660 个独立事件编号**，覆盖 **228 个国家或地区**）：

| 维度 | 核心数据 | 关键解读 |
| --- | --- | --- |
| **高频灾害主体** | 洪水与风暴合计占 **63.05%** | 高频并不等同于高损；地震记录远少于洪水，但已报告损失逼近洪水 |
| **帕累托尾部风险** | 前 **10.16%**（486 条）贡献 **80%** 已报告损失 | 在 4,783 条已知损失记录中呈显著重尾分布，均值极易受尾部牵引 |
| **经济损失缺失率** | **66.62%**（死亡人数缺失 **30.16%**） | 严禁将未知填零；所有金额统计必须与覆盖率并列呈现 |
| **国家层面分化** | 频次前三：美 / 中 / 印；损失前三：美 / 中 / 日（占 **58.4%**） | 频次榜与损失榜衡量不同维度，需结合资产密度与覆盖率综合研判 |

---

## Power BI 看板与星型模型数据（Star Schema）

为了让业务方无需运行代码即可在 Power BI 中自由筛选与下钻，本项目通过 `src/bi_export.py` 自动导出可直接导入 Power BI Desktop 的星型模型数据表：

- **4 张标准 BI 表（[`reports/bi/`](reports/bi/)）：** 包含 `dim_calendar`、`dim_geography`、`dim_disaster_type` 三张维度表与 `fact_disaster_summary` 聚合事实表（单向 `1:*` 关系，全缺失分组保留为空值，不暴露逐行敏感原始数据）。
- **看板布局与使用说明（[`powerbi/README.md`](powerbi/README.md)）：** 在 Power BI Desktop 中直接导入这 4 张 CSV 并建立模型关联即可快速搭建交互式仪表盘（见上方高管总览图布局）。

---

## 核心交付物导航

- 📊 **[完整中文分析报告](reports/case-study.zh-CN.md)** | **[Full English Report](reports/case-study.en.md)**：结构、清洗逻辑、八大模块深度洞察与 Power BI 落地说明。
- 🧭 **[Power BI 看板说明](powerbi/README.md)**：星型模型 ER 关系图、`reports/bi/` 表格说明与 Power BI Desktop 建表画图步骤。
- 📓 **[已执行 Jupyter Notebook](notebooks/disaster_analysis.ipynb)**：端到端代码运行记录与内嵌图表。
- 🌐 **[离线交互式国家排名（HTML）](reports/figures/08_country_explorer.html)**：下载后浏览器直接打开，支持按覆盖率着色与悬停明细（GitHub 不直接渲染交互脚本）。
- 📚 **配套文档：** [数据说明](docs/DATA.md) · [分析方法](docs/METHODOLOGY.md) · [简历表述与面试问答](docs/INTERVIEW.zh-CN.md)

---

## 快速复现

建议使用 Python 3.11+。在项目根目录运行：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

按 [数据说明](docs/DATA.md) 将原始 CSV 放置于 `data/raw/1970-2021_DISASTERS.csv`（或通过 `--input` 指定路径），随后一键运行：

```bash
python -m src.run                         # 清洗、汇总、导出 Power BI 星型表并生成全部图表
python -m unittest discover -s tests -v   # 运行 6 项统计口径、缺失值与星型模型回归测试
python tools/execute_notebook.py          # 重新执行并校验 Notebook
```

> 原始 CSV 不随仓库分发；输入文件 SHA-256 指纹及精确指标保存在 [`reports/summary.json`](reports/summary.json)，仓库内已保存的图表、汇总表、BI 星型表与双语报告均可直接查阅。

---

## 项目目录

```text
global-disaster-analysis/
├── src/                # 核心管线：校验清洗 (analysis.py)、BI导出 (bi_export.py)、可视化 (visuals.py)、入口 (run.py)
├── powerbi/            # Power BI 看板说明与 .pbix 存放目录
├── reports/            # 中英文分析报告、汇总表 (tables/)、BI 星型表 (bi/)、9 张高清图表及交互 HTML
├── notebooks/          # 已执行的端到端分析 Notebook
├── tests/              # 统计口径、缺失值策略与星型模型外键完整性单元测试
├── docs/               # 数据字典、方法论、简历与面试讲解指南
├── tools/              # Notebook 自动化执行与公开包打包工具
└── LICENSE             # MIT 开源许可证
```

---

## 数据来源与开源协议

- **代码与文档许可：** 本仓库所有代码、文档、Power BI 语义脚本及分析报告均采用 **[MIT License](LICENSE)** 开源。
- **第三方数据说明：** 历史灾害数据来源登记为 [Kaggle: ALL NATURAL DISASTERS 1900-2021 / EOSDIS](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis)，字段结构参考 [EM-DAT 官方规范](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/)。第三方原始数据遵循其原有条款，本仓库不提供原始数据再分发授权。
