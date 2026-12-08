# Global Disaster Analysis

[![Python](https://img.shields.io/badge/Python-3.11%2B-1B365D?logo=python&logoColor=white)](src/)
[![Pandas & NumPy](https://img.shields.io/badge/Data-Pandas%20%7C%20NumPy-3B6E9C)](src/analysis.py)
[![Visualization](https://img.shields.io/badge/Viz-Matplotlib%20%7C%20Plotly-2A9D8F)](src/visuals.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569)](LICENSE)

[English README](README.en.md) · [中文分析报告](reports/case-study.zh-CN.md) · [English Report](reports/case-study.en.md)

基于 1970—2020 年全球自然灾害历史记录的数据分析项目，重点梳理灾害的时空分布、经济损失集中度，以及数据缺失对结论的影响。

![全球自然灾害数据总览](reports/figures/00_executive_dashboard.png)

---

## 这个项目在回答什么

自然灾害数据往往同时受到“实际灾害发生”和“各国上报完整度”两方面的影响。本项目从原始 CSV 出发，用 Python 完成清洗、核验、统计和出图，主要围绕三个问题展开：

1. **分布特征**：过去五十余年间，全球灾害记录在年份、月份、大洲和灾害类型上是怎么分布的？
2. **经济损失集中度**：少数特大灾害记录贡献了多大比例的已报告经济损失？
3. **数据缺失的影响**：超过六成的记录缺少经济损失数据，这会怎样限制跨国家和跨年代的比较？

---

## 主要发现（1970—2020）

分析统一选取 **1970—2020 年**，包含 **14,329 条国家级灾害影响记录**（对应 **12,660 个独立事件**，涉及 **228 个国家或地区**）：

| 维度 | 统计结果 | 说明 |
| --- | --- | --- |
| 最高频灾害 | 洪水与风暴合计占 **63.05%** | 发生次数多不代表损失最高；地震频次远低于洪水，但已报告损失接近洪水 |
| 损失集中度 | 前 **486 条**（10.16%）贡献 **80%** 损失 | 基于 4,783 条有金额数据的记录，呈明显的长尾分布 |
| 字段缺失率 | 经济损失缺失 **66.62%**，死亡人数缺失 **30.16%** | 缺失值统一留空，不填零；看金额时必须同步看覆盖率 |
| 国家排名差异 | 记录数前三：美、中、印；损失前三：美、中、日（占 **62.12%**） | 频次榜和损失榜衡量不同侧面，不能直接当成“最危险国家排名” |

---

## 查看成果

- **[中文完整分析报告](reports/case-study.zh-CN.md)** / **[English Report](reports/case-study.en.md)**：数据结构、清洗口径和八个维度的图文分析。
- **[Jupyter Notebook](notebooks/disaster_analysis.ipynb)**：完整运行记录、汇总表与内嵌图表。
- **[交互式国家排名（HTML）](reports/figures/08_country_explorer.html)**：下载后用浏览器离线打开，可按覆盖率配色并悬停查看前 20 国明细（GitHub 不直接渲染交互脚本）。
- **[BI 汇总表](reports/bi/)**：按年份、国家和灾种整理好的 4 张 CSV 表，可直接导入 Power BI 做交互式筛选和画图。
- **补充文档**：[数据说明](docs/DATA.md) · [分析方法](docs/METHODOLOGY.md) · [简历与面试整理](docs/INTERVIEW.zh-CN.md)

---

## 本地复现

建议使用 Python 3.11 及以上版本，在项目根目录运行：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

按 [数据说明](docs/DATA.md) 将原始 CSV 放入 `data/raw/1970-2021_DISASTERS.csv`（或用 `--input` 指定路径），然后运行：

```bash
python -m src.run                         # 清洗数据、输出汇总表与 BI 表、重绘全部图表
python -m unittest discover -s tests -v   # 运行单元测试，校验计数与缺失值口径
python tools/execute_notebook.py          # 重新执行并校验 Notebook
```

> 原始 CSV 不随仓库分发；输入文件指纹和关键统计结果保存在 [summary.json](reports/summary.json)。即使没有原始文件，仓库内已保存的报告、图表和汇总表也都可以直接查看。

---

## 目录结构

```text
global-disaster-analysis/
├── src/                # 数据清洗与指标计算 (analysis.py)、BI 表导出 (bi_export.py)、出图 (visuals.py)、入口 (run.py)
├── reports/            # 中英文分析报告、汇总表 (tables/)、BI 表 (bi/)、图表 (figures/)
├── notebooks/          # 已执行的分析 Notebook
├── tests/              # 统计口径与缺失值回归测试
├── docs/               # 数据字典、方法说明与面试整理
├── tools/              # Notebook 执行与公开包打包脚本
└── LICENSE             # MIT 许可证
```

---

## 数据来源与许可

- **代码与文档**：采用 [MIT License](LICENSE) 开源。
- **第三方数据**：历史灾害数据来源登记为 [Kaggle: ALL NATURAL DISASTERS 1900-2021 / EOSDIS](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis)，字段结构参考 [EM-DAT 官方文档](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/)。原始数据遵循原平台条款，本仓库不负责再分发。
