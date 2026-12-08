# Multidimensional Analysis of Global Natural Disaster Records (1970–2020)

[中文分析报告](case-study.zh-CN.md) · [English Project Overview](../README.en.md) · [Power BI Guide](../powerbi/README.md)

---

## Executive Summary

Historical disaster databases capture both the physical occurrence of natural hazards and the uneven maturity of national reporting systems. Analyzing **14,329 country-level disaster impact records from 1970–2020** (spanning **12,660 distinct event IDs** across **228 countries and territories**), this study delivers an end-to-end reproducible analytics pipeline spanning Python data engineering, statistical profiling, publication-grade visualization, and a Power BI Star Schema semantic layer.

![Executive Overview Dashboard Blueprint](figures/00_executive_dashboard.png)

| Headline KPI | Result | Methodological Scope |
| --- | --- | --- |
| **Analysis Population** | **14,329 country-impact records** (1970–2020) | Excludes 315 unverified 2021 rows |
| **Dominant Hazard Types** | Floods & Storms = **63.05%** | Row-level count (`size`), including unnamed events |
| **Reported Nominal Loss** | **$3.67 Trillion USD** | Sum of 4,783 observed-loss records; nominal USD |
| **Pareto Loss Concentration** | Top **10.16%** (486 records) = **80%** of loss | Observed-loss denominator; severe tail risk |
| **Economic Loss Missingness** | **66.62%** (Deaths missing: 30.16%) | Strictly preserved as `NaN`; never zero-filled |

**Key Takeaways at a Glance:**
1. **Frequency vs. Severity Divergence:** Floods and storms dominate record counts, yet storms and earthquakes account for disproportionate economic damage—frequency rankings alone miss severe tail hazards.
2. **Extreme Pareto Tail Risk:** Within observed-loss records, just **10.16%** of records generate **80%** of cumulative reported damages, making arithmetic means highly sensitive to outlier catastrophes.
3. **Coverage as a Mandatory Guardrail:** Over two-thirds of records lack economic loss values, and coverage varies sharply across years and continents. Monetary rankings must always be interpreted alongside reporting completeness.

---

## 1. Analytical Scope & Framework

In disaster risk intelligence and public-sector analytics, single-metric summaries frequently mislead: frequency counts overlook rare mega-catastrophes, while raw monetary rankings risk mistaking poor reporting coverage for low vulnerability. This study addresses three connected questions:

1. **Spatiotemporal & Hazard Structure:** How are recorded impacts distributed across 51 years, calendar months, continents, and disaster types?
2. **Tail-Risk Concentration:** To what extent do a small fraction of extreme country-impact records dominate reported economic losses?
3. **Data Quality & BI Enablement:** How does missingness constrain cross-country and cross-decade comparisons, and how can clean Star Schema exports power an executive Power BI dashboard?

The pipeline follows a reproducible **Python (Pandas / NumPy) → Matplotlib / Plotly → Power BI Star Schema** architecture so every KPI in the reports, charts, notebook, and BI tables reconciles to the exact same validated population.

---

## 2. Data Architecture & Quality Baseline

### 2.1 Source, Scale, and Observation Grain

The study uses the public historical snapshot `1970-2021_DISASTERS.csv` (**14,644 rows × 47 columns**; SHA-256 recorded in [summary.json](summary.json)), documented under [ALL NATURAL DISASTERS 1900-2021 / EOSDIS on Kaggle](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis) and aligned with the [EM-DAT country-impact table schema](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/).

Each row represents **one disaster's impact in one country**. The primary key `Dis No` follows a `year-event sequence-ISO` pattern (e.g., `2000-0001-AAA`). Cross-border events therefore generate multiple country-level rows: the 14,329 records in 1970–2020 correspond to **12,660 distinct `Event_ID`s**. All frequency metrics consistently use country-impact records to prevent conflating distinct global events with national impacts.

### 2.2 Schema Structure

| Field Group | Representative Columns | Analytical Role |
| --- | --- | --- |
| **Identifiers & Taxonomy** | `Dis No`, `Disaster Group`, `Disaster Type`, `Event Name` | Uniqueness checks, hazard grouping, grain reconciliation |
| **Geography** | `Country`, `ISO`, `Region`, `Continent`, coordinates | Country- and continent-level spatial comparisons |
| **Timing** | `Year`, `Start Month`, start/end date components | Window selection, annual trends, calendar-month profile |
| **Human Impacts** | `Total Deaths`, `Total Affected`, `No Injured`, `No Homeless` | Completeness profiling and observed human totals |
| **Economic Impacts** | `Total Damages ('000 US$)`, insured damages, `CPI` | Nominal loss totals and Pareto concentration modeling |
| **Response Context** | `Appeal`, `Declaration`, aid contributions | Background context; excluded from primary rankings |

On import, 28 columns are string/object types and the rest are numeric. Integer concepts such as `Start Month` or casualty counts appear as floating-point columns whenever nulls are present.

### 2.3 Distinguishing Missingness from True Zeros (Illustrative Layout)

The constructed rows below (not actual records) illustrate three critical schema rules:

| Dis No | Year | Disaster Type | Country / ISO | Start Month | Total Deaths | Total Damages ('000 US$) |
| --- | --- | --- | --- | --- | --- | --- |
| 2000-0001-AAA | 2000 | Flood | Example Country A / AAA | 7 | 12 | 25000 |
| 2000-0001-BBB | 2000 | Flood | Example Country B / BBB | 7 | *Missing* | 8000 |
| 2000-0002-AAA | 2000 | Storm | Example Country A / AAA | *Missing* | 0 | *Missing* |

- **Cross-border grain:** Rows 1 and 2 share event ID `2000-0001` across two countries.
- **Zero ≠ Missing:** Row 3 explicitly records `0` deaths; Row 2 is unknown and must never be imputed as zero.
- **Optional names:** **10,999 raw rows (75.11%)** lack an `Event Name`, so counts must use `size()` rather than `count()` on optional text fields.

### 2.4 Raw Dataset Sparsity

The six most incomplete fields in the raw 14,644-row file highlight why auxiliary financial columns cannot support broad cross-country rankings:

| Raw Field | Missing Records | Share of Raw Dataset |
| --- | --- | --- |
| Reconstruction Costs ('000 US$) | 14,613 | 99.79% |
| Aid Contribution | 13,967 | 95.38% |
| Associated Dis2 | 13,946 | 95.23% |
| Local Time | 13,879 | 94.78% |
| Disaster Subsubtype | 13,600 | 92.87% |
| Insured Damages ('000 US$) | 13,550 | 92.53% |

---

## 3. Data Engineering & Metric Definitions

### 3.1 Validation & Cleaning Pipeline

`src/analysis.py` enforces an 8-stage deterministic pipeline: **load → schema check → text normalization → strict numeric parsing → fixed-window filtering → ID/ISO integrity checks → impact & month validation → feature derivation**.

| Pipeline Stage | Validation / Transformation Rule | Analytical Purpose |
| --- | --- | --- |
| **Schema Check** | Require all 10 core identifier, time, geography, and impact columns | Catch upstream schema drift immediately |
| **Text Normalization** | Trim leading/trailing whitespace; map empty strings to `pd.NA` | Prevent split categories (e.g., `"Extreme temperature "`) |
| **Numeric Parsing** | Coerce numerics strictly; raise `ValueError` on non-null unparseable strings | Eliminate silent data corruption |
| **Fixed Window** | Filter to 1970–2020 (315 rows excluded) | Keep one consistent population; exclude unverified 2021 data |
| **ID & ISO Integrity** | Enforce unique `Dis No`, regex format, and `Dis No` suffix == `ISO` | Guarantee traceability and accurate country grouping |
| **Impact & Month Checks** | Reject negative/infinite values; allow integer months 1–12 only | Avoid artificial monthly spikes or silent date imputation |
| **Feature Derivation** | Derive `Event_ID`, `Decade`, and `Month_Invalid` flags | Enable grain audits, decade summaries, and BI dimensions |

The raw input contains **0 exact duplicate rows**, zero invalid months (**0**), and **266 unknown start months**. Incomplete impact rows remain in the population so frequency analyses reflect full coverage.

### 3.2 Core Metric Definitions

| Metric | Formula | Denominator / Unit |
| --- | --- | --- |
| **Country-Impact Records** | Row count of unique `Dis No` (`size`) | Records (unnamed events included) |
| **Loss Coverage (%)** | Non-null damage records / total group records | Percentage (observed zeros count as known) |
| **Reported Economic Loss** | Sum of observed damages (`sum(min_count=1)`) | Input: USD thousands; charts: USD billions |
| **80% Loss Concentration** | Minimum descending-rank count reaching 80% loss / observed-loss count | Observed-loss sample only |
| **Calendar-Month Share** | Records in month / valid-month records | Unknown months excluded from monthly module only |

> **Methodological Discipline:** Monetary figures remain in **nominal USD** (raw `CPI` base-year conventions are unverified). Extreme loss observations are retained because tail risk is the primary focus of concentration analysis, and all-missing groups display `Unknown` (`NaN` / `BLANK()`) rather than zero.

---

## 4. Analytical Findings (Eight Core Modules)

### 4.1 Temporal Trend: Record Volumes Peaked in the 2000s Before Stabilizing

![Figure 1: Annual country-impact record counts](figures/01_annual_records.png)

- **Core Finding:** Recorded country-level impacts rose sharply from the 1970s to a window peak of **532 records in 2002**. Complete decade totals show 2000–2009 had the highest annual average, followed by a modest pullback in 2010–2019 rather than a monotonic upward line.

| Period | Country-Impact Records | Annual Average |
| --- | --- | --- |
| 1970–1979 | 911 | 91.1 |
| 1980–1989 | 1,801 | 180.1 |
| 1990–1999 | 2,975 | 297.5 |
| 2000–2009 | 4,476 | 447.6 |
| 2010–2019 | 3,768 | 376.8 |

- **Interpretation & Boundary:** The trajectory blends true hazard occurrence with historical expansion in global disaster documentation. Without a constant-coverage baseline, this series should not be used alone to attribute climate-change effects or policy impact.

---

### 4.2 Disaster Types: Frequency Leaders Differ from Monetary Loss Leaders

![Figure 2: Country-impact records by disaster type](figures/02_disaster_types.png)

- **Core Finding:** Floods and storms account for **63.05%** of all records. However, monetary severity tells a different story: storms exceed floods in reported nominal losses, and earthquakes—despite far fewer records—approach flood-level total damages.

| Disaster Type | Records | Record Share | Loss Coverage | Reported Loss (USD B) |
| --- | --- | --- | --- | --- |
| Flood | 5,112 | 35.68% | 33.59% | 872.55 |
| Storm | 3,922 | 27.37% | 52.35% | 1,587.51 |
| Epidemic | 1,431 | 9.99% | 0.00% | Unknown |
| Earthquake | 1,118 | 7.80% | 42.58% | 828.91 |
| Landslide | 703 | 4.91% | 12.09% | 10.99 |
| Drought | 675 | 4.71% | 28.15% | 183.90 |
| Extreme temperature | 582 | 4.06% | 11.00% | 62.65 |
| Wildfire | 436 | 3.04% | 35.32% | 118.89 |
| Volcanic activity | 214 | 1.49% | 16.82% | 4.74 |
| Insect infestation | 93 | 0.65% | 5.38% | 0.23 |
| Mass movement (dry) | 41 | 0.29% | 4.88% | 0.01 |
| Animal accident | 1 | 0.01% | 0.00% | Unknown |
| Impact | 1 | 0.01% | 100.00% | 0.03 |

- **Interpretation & Boundary:** Effective risk assessment separates high-frequency operational hazards from low-frequency, high-severity tail events. Categories with 0% loss coverage (such as *Epidemic*) have *unknown*—not zero—economic impacts.

---

### 4.3 Data Quality: Over Two-Thirds of Records Lack Economic Loss Values

![Figure 3: Missingness in core analytical fields](figures/03_missingness.png)

- **Core Finding:** Economic loss is missing in **66.62%** of records (leaving 4,783 observed records), while deaths and affected-person counts are missing in over 20–30%. Start month is the most complete field at 98.14% coverage.

| Core Field | Observed Records | Missing Records | Missing Share |
| --- | --- | --- | --- |
| Total Deaths | 10,008 | 4,321 | 30.16% |
| Total Affected | 10,771 | 3,558 | 24.83% |
| Total Damages ('000 US$) | 4,783 | 9,546 | 66.62% |
| Start Month | 14,063 | 266 | 1.86% |

- **Interpretation & Boundary:** Frequency analysis (n = 14,329) and monetary analysis (n = 4,783) operate on fundamentally different sample sizes. Because missingness is not proven to be random (MCAR), mean imputation is avoided.

---

### 4.4 Loss Concentration: ~10% of Observed Records Drive 80% of Reported Losses

![Figure 4: Concentration of reported economic loss](figures/04_loss_concentration.png)

- **Core Finding:** Among **4,783 country-impact records with observed economic loss**, the top **486 records (10.16%)** account for **80%** of total reported loss.
- **Interpretation & Boundary:** In heavily right-skewed distributions, averages are dominated by extreme tail events; concentration curves and quantiles provide much stronger decision support. The denominator is the observed-loss sample (including observed zeros, excluding missing rows), so this finding should not be oversimplified to "10% of all global disasters cause 80% of all true losses."

---

### 4.5 Annual Economic Loss vs. Coverage: Reading Spikes in Context

![Figure 5: Annual reported economic loss and loss coverage](figures/05_loss_and_coverage.png)

- **Core Finding:** Reported annual losses are punctuated by sharp tail-driven spikes—peaking in **2011 (USD 364.10B)** and **2017 (USD 326.08B)**. Simultaneously, annual loss coverage fluctuates substantially, dropping to **16.06% in 2019**.
- **Interpretation & Boundary:** Pairing monetary totals with coverage on a shared timeline prevents false conclusions: a lower nominal total in a low-coverage year does not prove lower real-world damage.

---

### 4.6 Calendar Months: Global Bimodal Peaks in January and July–August

![Figure 6: Country-impact records by start month](figures/06_calendar_month.png)

- **Core Finding:** Across 14,063 valid-month records, **January (1,591)** ranks highest, followed by **July (1,476)** and **August (1,490)**. January's volume is driven by a mix of storm (382), flood (372), epidemic (352), rather than a single weather phenomenon.

| Start Month | Records | Share of Valid-Month Records |
| --- | --- | --- |
| 1 | 1,591 | 11.31% |
| 2 | 926 | 6.58% |
| 3 | 912 | 6.49% |
| 4 | 997 | 7.09% |
| 5 | 1,102 | 7.84% |
| 6 | 1,188 | 8.45% |
| 7 | 1,476 | 10.50% |
| 8 | 1,490 | 10.60% |
| 9 | 1,252 | 8.90% |
| 10 | 1,150 | 8.18% |
| 11 | 958 | 6.81% |
| 12 | 1,021 | 7.26% |

- **Interpretation & Boundary:** Because Northern and Southern Hemisphere seasons are inverted—and slow-onset hazards follow different start-month conventions—global monthly totals serve as a starting point for regional and hazard-specific segmentation rather than a single global seasonal cycle.

---

### 4.7 Geography × Hazard Matrix: Distinct Continental Risk Profiles

![Figure 7: Disaster type by continent](figures/07_type_continent.png)

- **Core Finding:** Asia leads overall frequency, anchored by **2,103 flood records**. Africa's **856 epidemic records** and Europe's **272 extreme-temperature records** highlight sharply divergent regional hazard mixes.

| Continent | Records | Record Share | Reported Loss Share | Loss Coverage |
| --- | --- | --- | --- | --- |
| Asia | 5,675 | 39.60% | 43.51% | 37.60% |
| Americas | 3,421 | 23.87% | 41.87% | 38.97% |
| Africa | 2,763 | 19.28% | 1.01% | 10.64% |
| Europe | 1,821 | 12.71% | 10.98% | 39.32% |
| Oceania | 649 | 4.53% | 2.64% | 47.15% |

- **Interpretation & Boundary:** Asia and the Americas represent the vast majority of reported nominal losses, whereas Africa exhibits much lower loss coverage—underscoring why low reported monetary totals cannot be equated with low economic vulnerability.

---

### 4.8 Country Rankings: Record Leaders vs. Monetary Loss Leaders

![Figure 8: Top ten countries by record count](figures/08_country_records.png)

> 💡 **Interactive Explorer:** Download and open the offline [Top 20 Country Ranking (HTML)](figures/08_country_explorer.html) to inspect countries colored by loss coverage with hover details for nominal loss (USD B).

| Country or Territory | Records | Loss Coverage | Reported Loss (USD B) |
| --- | --- | --- | --- |
| United States of America (the) | 920 | 60.98% | 1,177.16 |
| China | 895 | 60.00% | 583.20 |
| India | 645 | 27.75% | 137.26 |
| Philippines (the) | 602 | 58.97% | 28.45 |
| Indonesia | 512 | 26.37% | 33.71 |
| Bangladesh | 315 | 13.65% | 21.54 |
| Japan | 266 | 45.86% | 519.60 |
| Mexico | 253 | 35.18% | 53.87 |
| Viet Nam | 237 | 55.70% | 23.33 |
| Australia | 235 | 72.77% | 61.19 |

- **Core Finding:** The **United States (920)**, **China (895)**, and **India (645)** lead in country-impact counts. By reported economic loss, however, the top three shift to the **United States, China, and Japan**, jointly accounting for **62.12%** of all reported losses.
- **Interpretation & Boundary:** Japan's divergence between frequency rank and monetary rank reinforces why country comparisons require three metrics together: count, reported loss, and coverage. Absolute counts are not normalized for population, land area, or GDP and do not represent a "most dangerous countries" index.

---

## 5. BI Enablement: Power BI Star Schema Exports

To transition these findings from static reports to self-service executive exploration, `src/bi_export.py` automatically exports a clean **Power BI Star Schema** to [`reports/bi/`](bi/), documented in [`powerbi/README.md`](../powerbi/README.md):

- **Star Schema Tables:** Three dimension tables (`dim_calendar`, `dim_geography`, `dim_disaster_type`) connect to one aggregated fact table (`fact_disaster_summary` at the `year × iso × disaster_type_id` grain) via clean `1:*` single-direction relationships—preserving data-redistribution boundaries while enabling dynamic cross-filtering in Power BI Desktop.
- **Null-Safe Aggregation:** All-missing groups preserve blank values rather than zeros, keeping Power BI visuals aligned with the Python missing-value policy.

---

## 6. Strategic Implications & Next Steps

1. **Dual-Track Risk Governance:** Monitor recurring high-frequency hazards (floods, storms) separately from extreme tail-loss drivers (top 10% observed records) so averages never obscure catastrophic exposure.
2. **Coverage-Stratified Modeling:** Future extensions should segment countries and decades into comparable reporting-coverage tiers and run missing-data sensitivity checks.
3. **Exposure-Normalized Risk Rates:** Answering "where is real risk rising?" requires joining external denominators—World Bank population, GDP, asset stock, and verified constant-price deflators.

---

## 7. Conclusion & References

Across 14,329 country-impact records from 1970–2020, global disaster documentation is dominated in volume by floods and storms, led regionally by Asia, and heavily concentrated in economic loss at both the record and country levels. Because 66.62% of economic loss values are unobserved and reporting completeness varies widely, pairing impact metrics with explicit coverage guardrails is essential for credible analysis.

By combining deterministic Python validation, strict missing-value hygiene, unified visual storytelling, and a ready-to-load Power BI Star Schema, this project demonstrates an end-to-end analytics workflow built for both methodological rigor and executive clarity.

### References
- [Kaggle: ALL NATURAL DISASTERS 1900-2021 / EOSDIS](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis)
- [EM-DAT: Core Structure of the Database](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/)
- [EM-DAT: Public Table and Field Definitions](https://doc.emdat.be/docs/data-structure-and-content/emdat-public-table/)
- [EM-DAT: Caveat of Missing Data](https://files.emdat.be/docs/20240725%20Caveat%20of%20missing%20data%20in%20EM-DAT.pdf)

> **Reproducibility:** Run `python -m src.run` to regenerate all tables, Power BI star-schema exports, and figures. Aggregate tables are in [`reports/tables/`](tables/); the input SHA-256 fingerprint and reconciled KPIs are in [`reports/summary.json`](summary.json).
