# Global Disaster Analysis | End-to-End Analytics & Power BI Star Schema

[![Python](https://img.shields.io/badge/Python-3.11%2B-1B365D?logo=python&logoColor=white)](src/)
[![Pandas & NumPy](https://img.shields.io/badge/Data-Pandas%20%7C%20NumPy-3B6E9C)](src/analysis.py)
[![Visualization](https://img.shields.io/badge/Viz-Matplotlib%20%7C%20Plotly-2A9D8F)](src/visuals.py)
[![Power BI](https://img.shields.io/badge/BI-Power%20BI%20Star%20Schema-D95F02)](powerbi/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569)](LICENSE)

[中文 README](README.md) · [Full English Report](reports/case-study.en.md) · [中文完整报告](reports/case-study.zh-CN.md) · [Power BI Guide](powerbi/README.md)

**An end-to-end, reproducible data analytics portfolio project analyzing 51 years of global natural disaster records (1970–2020)—combining strict Python ETL & QA, Pareto tail-risk profiling, unified publication-grade visualization, and a ready-to-load Power BI Star Schema.**

![Executive Overview Dashboard Blueprint](reports/figures/00_executive_dashboard.png)

---

## Project Scope & Business Questions

Historical disaster records reflect both natural hazard occurrence and uneven national reporting capacity. Built independently from raw ingestion to executive BI enablement, this project answers three core questions:

1. **Spatiotemporal & Hazard Structure:** How are country-level disaster records distributed across 51 years, calendar months, continents, and hazard types?
2. **Economic Tail-Risk Concentration:** How heavily are reported monetary losses concentrated in a small subset of extreme country-impact records?
3. **Data Quality & BI Enablement:** How does 66.6% economic loss missingness constrain interpretation, and how can clean Star Schema tables feed directly into a Power BI dashboard?

---

## End-to-End Analytics Architecture

```mermaid
flowchart LR
    A["Raw CSV<br/>1970-2021_DISASTERS.csv<br/>14,644 rows × 47 cols"] --> B["Python ETL & QA<br/>src/analysis.py<br/>Schema/ISO/Null Gates"]
    B --> C["Aggregated Metrics<br/>reports/tables/*.csv<br/>summary.json"]
    B --> D["Unified Visual Suite<br/>src/visuals.py<br/>9 PNGs + Interactive HTML"]
    B --> E["Power BI Star Schema<br/>src/bi_export.py<br/>reports/bi/*.csv"]
    C --> F["Bilingual Reports<br/>case-study.en.md<br/>case-study.zh-CN.md"]
    E --> G["Power BI Dashboard<br/>powerbi/README.md<br/>Executive Overview & Slicers"]
```

---

## Key Findings at a Glance (1970–2020)

Anchored to a single fixed **1970–2020** window covering **14,329 country-level disaster impact records** (**12,660 distinct event IDs** across **228 countries and territories**):

| Analytical Dimension | Key Metric | Executive Takeaway |
| --- | --- | --- |
| **Dominant Hazards** | Floods & Storms = **63.05%** of records | Frequency leaders differ from severity leaders: earthquakes approach flood-level damages with far fewer records |
| **Pareto Tail Risk** | Top **10.16%** (486 records) = **80%** of reported loss | Severe right-skewed tail among 4,783 observed-loss records; means are easily distorted by mega-catastrophes |
| **Data Missingness** | **66.62%** missing loss (**30.16%** missing deaths) | Unknown impacts are never zero-filled; monetary metrics are always paired with coverage % |
| **Country Divergence** | Count Top 3: US / China / India · Loss Top 3: US / China / Japan (**62.12%**) | Comparing count, reported loss, and coverage together avoids misleading single-metric country rankings |

---

## Power BI Integration (Star Schema)

To bridge Python analytics with self-service executive dashboards, `src/bi_export.py` automatically exports four clean Star Schema CSV tables ready for Power BI Desktop:

- **Star Schema Export ([`reports/bi/`](reports/bi/)):** Exports `dim_calendar`, `dim_geography`, `dim_disaster_type`, and aggregated `fact_disaster_summary` (`1:*` single-direction relationships; blank values preserved for unobserved groups; no row-level raw data redistribution).
- **Dashboard Guide ([`powerbi/README.md`](powerbi/README.md)):** Step-by-step instructions to import the four CSVs into Power BI Desktop, link the relationships in Model View, and build the executive overview dashboard.

---

## Explore the Deliverables

- 📊 **[Full English Report](reports/case-study.en.md)** | **[中文完整报告](reports/case-study.zh-CN.md)**: Schema audit, cleaning policy, eight insight-driven modules, and Power BI architecture.
- 🧭 **[Power BI Dashboard Guide](powerbi/README.md)**: Star Schema ER diagram, table descriptions, and Power BI Desktop setup guide.
- 📓 **[Executed Jupyter Notebook](notebooks/disaster_analysis.ipynb)**: End-to-end reproducible workflow with embedded charts.
- 🌐 **[Offline Interactive Country Ranking (HTML)](reports/figures/08_country_explorer.html)**: Download and open locally in any browser for hover metrics colored by loss coverage (GitHub does not execute HTML scripts inline).
- 📚 **Supporting Docs:** [Data Dictionary (ZH)](docs/DATA.md) · [Methodology (ZH)](docs/METHODOLOGY.md) · [Interview & Resume Guide (ZH)](docs/INTERVIEW.zh-CN.md)

---

## Quick Start & Reproducibility

Python 3.11+ is recommended. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Place a compatible raw CSV at `data/raw/1970-2021_DISASTERS.csv` (or pass `--input /path/to/file.csv`), then run:

```bash
python -m src.run                         # Run ETL, metrics, BI export & chart generation
python -m unittest discover -s tests -v   # Execute 6 regression & star-schema integrity tests
python tools/execute_notebook.py          # Re-execute and sanitize the companion notebook
```

> Raw CSV rows are not redistributed. The input SHA-256 fingerprint and reconciled KPIs are stored in [`reports/summary.json`](reports/summary.json); all generated figures, aggregate tables, BI star-schema CSVs, and reports can be inspected directly without the raw file.

---

## Repository Structure

```text
global-disaster-analysis/
├── src/                # Core pipeline: validation (analysis.py), BI export (bi_export.py), visuals (visuals.py), runner (run.py)
├── powerbi/            # Power BI dashboard guide and .pbix workspace directory
├── reports/            # Bilingual analytical reports, aggregate tables, BI star schema (bi/), 9 PNGs & interactive HTML
├── notebooks/          # Executed end-to-end analysis notebook
├── tests/              # Unit & regression tests for metrics, missingness, and BI star-schema integrity
├── docs/               # Data dictionary, methodology, and resume/interview preparation notes
├── tools/              # Notebook runner and allowlist public release packager
└── LICENSE             # MIT License
```

---

## Data Attribution & License

- **Code & Documentation License:** All code, documentation, Power BI semantic artifacts, and generated reports in this repository are released under the **[MIT License](LICENSE)**.
- **Third-Party Dataset Terms:** The historical disaster snapshot is documented under [ALL NATURAL DISASTERS 1900-2021 / EOSDIS on Kaggle](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis) and follows the [EM-DAT database structure](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/). Third-party raw data remains subject to its original license terms and is excluded from repository distribution.
