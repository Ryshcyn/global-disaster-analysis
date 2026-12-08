# Global Disaster Analysis

[![Python](https://img.shields.io/badge/Python-3.11%2B-1B365D?logo=python&logoColor=white)](src/)
[![Pandas & NumPy](https://img.shields.io/badge/Data-Pandas%20%7C%20NumPy-3B6E9C)](src/analysis.py)
[![Visualization](https://img.shields.io/badge/Viz-Matplotlib%20%7C%20Plotly-2A9D8F)](src/visuals.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569)](LICENSE)

[中文 README](README.md) · [Full English Report](reports/case-study.en.md) · [中文分析报告](reports/case-study.zh-CN.md)

An exploratory data analysis of historical global natural disaster records (1970–2020), examining spatiotemporal patterns, economic loss concentration, and how missing data constrains interpretation.

![Global Natural Disaster Overview](reports/figures/00_executive_dashboard.png)

---

## What This Project Explores

Historical disaster records reflect both real hazard events and uneven national reporting. Starting from the raw CSV, this project uses Python for validation, aggregation, and charting to answer three questions:

1. **Distribution**: How do recorded impacts vary across five decades, calendar months, continents, and disaster types?
2. **Loss Concentration**: How much of total reported economic damage comes from a small fraction of extreme records?
3. **Missing Data**: With over two-thirds of economic loss values missing, how should we read cross-country and cross-decade comparisons?

---

## Key Findings (1970–2020)

Using a fixed **1970–2020** window covering **14,329 country-level disaster impact records** (**12,660 distinct events** across **228 countries and territories**):

| Dimension | Finding | Takeaway |
| --- | --- | --- |
| Most Frequent Hazards | Floods & Storms = **63.05%** of records | High frequency does not equal highest damage; earthquakes approach flood-level losses with far fewer records |
| Loss Concentration | Top **486 records** (10.16%) = **80%** of reported loss | Steep right-skewed tail across 4,783 observed-loss records |
| Missing Data | Economic loss **66.62%** missing · Deaths **30.16%** missing | Unknown values remain blank (never zero-filled) and are always shown alongside coverage % |
| Country Divergence | Count Top 3: US, China, India · Loss Top 3: US, China, Japan (**62.12%**) | Frequency and monetary rankings measure different things and are not a "most dangerous countries" index |

---

## Explore the Project

- **[Full English Report](reports/case-study.en.md)** / **[中文分析报告](reports/case-study.zh-CN.md)**: Data structure, cleaning rules, and eight analytical modules.
- **[Executed Notebook](notebooks/disaster_analysis.ipynb)**: Reproducible code, summary tables, and embedded charts.
- **[Interactive Country Ranking (HTML)](reports/figures/08_country_explorer.html)**: Download and open offline in a browser to inspect the top 20 countries with hover metrics (GitHub does not run HTML scripts inline).
- **[BI-Ready Tables](reports/bi/)**: Four clean CSV tables organized by year, geography, and hazard type, ready to import into Power BI for interactive filtering and charting.
- **Additional Docs**: [Data Notes (ZH)](docs/DATA.md) · [Methodology (ZH)](docs/METHODOLOGY.md) · [Interview Notes (ZH)](docs/INTERVIEW.zh-CN.md)

---

## Reproduce Locally

Python 3.11+ is recommended. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Place the raw CSV at `data/raw/1970-2021_DISASTERS.csv` (or pass `--input /path/to/file.csv`), then run:

```bash
python -m src.run                         # Clean data, export summary & BI tables, regenerate figures
python -m unittest discover -s tests -v   # Run unit tests for counting and missing-value rules
python tools/execute_notebook.py          # Re-execute and validate the notebook
```

> Raw CSV rows are not redistributed. The input SHA-256 fingerprint and reconciled KPIs live in [summary.json](reports/summary.json). Saved reports, charts, and aggregate tables can all be viewed directly without the raw file.

---

## Repository Structure

```text
global-disaster-analysis/
├── src/                # Cleaning & metrics (analysis.py), BI export (bi_export.py), visuals (visuals.py), runner (run.py)
├── reports/            # Bilingual reports, summary tables (tables/), BI tables (bi/), figures (figures/)
├── notebooks/          # Executed analysis notebook
├── tests/              # Unit & regression tests for metrics and missing-value handling
├── docs/               # Data dictionary, methodology, and interview notes
├── tools/              # Notebook execution and public release packaging
└── LICENSE             # MIT License
```

---

## Data Attribution & License

- **Code & Documentation**: Released under the [MIT License](LICENSE).
- **Third-Party Data**: Documented under [Kaggle: ALL NATURAL DISASTERS 1900-2021 / EOSDIS](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis), following the [EM-DAT database structure](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/). Original dataset terms apply; raw rows are not redistributed here.
