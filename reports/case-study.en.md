# Multidimensional Analysis of Global Natural Disaster Records (1970–2020)

[中文分析报告](case-study.zh-CN.md) · [English Project Overview](../README.en.md)

---

## Executive Summary

Historical disaster records reflect both the physical occurrence of extreme natural events and wide differences in how countries document and value impacts. Analyzing **14,329 country-level disaster impact records from 1970–2020** (representing **12,660 distinct events** across **228 countries and territories**), this report examines three core questions: How are recorded disasters distributed across time, geography, and hazard types? How concentrated are reported economic losses? And how does missing data shape what we can reliably conclude?

![Global Natural Disaster Overview](figures/00_executive_dashboard.png)

| Headline Metric | Result | Notes |
| --- | --- | --- |
| Scope & Sample Size | **14,329 country-impact records** (1970–2020) | Excludes 315 unverified 2021 rows |
| Most Frequent Hazards | Floods & Storms = **63.05%** of records | Includes all records, named and unnamed |
| Reported Nominal Loss | **USD 3.67 Trillion** | Sum of 4,783 observed-loss records; nominal USD |
| Loss Concentration | Top **486 records** (10.16%) = **80%** of loss | Observed-loss denominator; steep Pareto tail |
| Core Field Missingness | Economic loss **66.62%** · Deaths **30.16%** | Unknown values retained as missing, never zero-filled |

Three takeaways stand out:
1. **Frequency and monetary severity diverge**: Floods and storms dominate event counts, yet storms and earthquakes account for disproportionate economic damage—looking at frequency alone misses severe tail hazards.
2. **Economic losses are heavily concentrated**: Within records that report monetary damage, roughly one in ten accounts for 80% of cumulative reported loss, making simple averages easily distorted by extreme catastrophes.
3. **Reporting coverage must accompany every monetary comparison**: More than two-thirds of records lack economic loss values, and coverage fluctuates sharply across continents and decades.

---

## 1. Background and Analytical Questions

Single-metric summaries rarely capture the reality of disaster risk. Focusing purely on record counts overlooks rare, high-impact earthquakes and mega-storms; focusing purely on nominal damage totals risks mistaking poor reporting coverage for low vulnerability.

To build a balanced picture, this report walks through three connected questions:
1. **Spatiotemporal & Hazard Structure**: How do recorded impacts vary across five decades, calendar months, continents, and disaster types?
2. **Economic Loss Concentration**: To what extent do a small number of extreme records and countries drive cumulative reported losses?
3. **Data Completeness & Boundaries**: Where are the largest reporting gaps, and how do they constrain cross-country and cross-decade comparisons?

---

## 2. Data Overview and Analytical Definitions

### 2.1 Scale and Unit of Observation

The raw historical dataset contains **14,644 rows and 47 columns** covering 1970–2021, following the EM-DAT public table structure. Because 2021 coverage is unverified, the analysis uses a single consistent window of **1970–2020**, yielding **14,329 records**.

An essential distinction in this dataset is between **country-level impact records** and **distinct global events**. Each row captures one disaster's impact in one country, keyed by `Dis No` (`year-event sequence-ISO`, such as `2000-0001-AAA`). When a cross-border disaster affects multiple countries, it generates multiple rows—the 14,329 records in our window correspond to **12,660 distinct event IDs**. All frequency metrics in this report consistently count country-impact records so the unit of observation never shifts mid-analysis.

### 2.2 Schema Breadth and Sparsity

While the table spans identifiers, geography, timing, casualties, economic damages, and emergency response fields, information density varies dramatically. The six most incomplete fields in the raw file all exceed 92% missingness:

| Raw Field | Missing Records | Share of Raw Dataset |
| --- | --- | --- |
| Reconstruction Costs ('000 US$) | 14,613 | 99.79% |
| Aid Contribution | 13,967 | 95.38% |
| Associated Dis2 | 13,946 | 95.23% |
| Local Time | 13,879 | 94.78% |
| Disaster Subsubtype | 13,600 | 92.87% |
| Insured Damages ('000 US$) | 13,550 | 92.53% |

Because auxiliary financial and response fields are rarely populated, the core analysis focuses on better-documented dimensions: time, continent and country, disaster type, deaths, affected populations, and total reported economic damage.

### 2.3 Cleaning Principles and Metric Definitions

Four rules keep the statistics consistent across every chart and table:

- **Unknown is not zero**: Blank entries for deaths or economic damage mean no figure was documented—not that zero impact occurred. All missing impact values remain null, and groups with zero observed losses are labeled *Unknown* rather than `0`.
- **Never count by event name**: **10,999 raw rows** (75.11%) have no `Event Name`. Every frequency metric counts rows directly via unique record IDs so unnamed events are never dropped.
- **Keep valid calendar months only**: Only integer months from 1 to 12 enter the monthly chart; the 266 records with unknown start months are excluded from that single module while remaining in all annual, regional, and hazard counts.
- **Retain nominal USD and tail extremes**: Because raw CPI base-year conventions are unverified, damages remain in nominal USD (converted from thousands to billions). Extreme high-loss observations are kept intact because tail concentration is central to the analysis.

The illustrative (synthetic) rows below highlight cross-border records and the difference between a recorded zero and a missing value:

| Dis No | Year | Disaster Type | Country / ISO | Start Month | Total Deaths | Total Damages ('000 US$) |
| --- | --- | --- | --- | --- | --- | --- |
| 2000-0001-AAA | 2000 | Flood | Example Country A / AAA | 7 | 12 | 25000 |
| 2000-0001-BBB | 2000 | Flood | Example Country B / BBB | 7 | *Missing* | 8000 |
| 2000-0002-AAA | 2000 | Storm | Example Country A / AAA | *Missing* | 0 | *Missing* |

---

## 3. Core Analytical Findings

### 3.1 Temporal Trend: Record Counts Peaked in the 2000s Before Leveling Off

![Figure 1: Annual country-impact record counts](figures/01_annual_records.png)

Recorded country-level impacts rose steadily from the 1970s to a window peak of **532 records in 2002**. After 2000, however, counts fluctuated at a high plateau rather than climbing monotonically. Grouping by complete ten-year periods makes this shift clear:

| Period | Country-Impact Records | Annual Average |
| --- | --- | --- |
| 1970–1979 | 911 | 91.1 |
| 1980–1989 | 1,801 | 180.1 |
| 1990–1999 | 2,975 | 297.5 |
| 2000–2009 | 4,476 | 447.6 |
| 2010–2019 | 3,768 | 376.8 |

The 2000–2009 decade averaged 447.6 records per year, followed by a pullback to 376.8 in 2010–2019. Because historical counts reflect both physical hazard occurrence and expanding global documentation capacity, this curve alone cannot isolate climate-change effects or attribute later declines to mitigation policy.

---

### 3.2 Disaster Types: Frequency Leaders Differ from Monetary Loss Leaders

![Figure 2: Country-impact records by disaster type](figures/02_disaster_types.png)

**Floods** (5,112 records) and **storms** (3,922 records) account for **63.05%** of all recorded impacts. Yet ranking hazards by reported monetary damage tells a very different story:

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

Storms generate nearly twice the reported nominal loss of floods (USD 1,587.51B vs. USD 872.55B), while **earthquakes**—with less than a quarter as many records as floods—reach USD 828.91B in reported damages. Effective risk planning must therefore separate recurring operational hazards from low-frequency, high-severity catastrophes. Meanwhile, *Epidemic* has 0% loss coverage in this window; its economic impact is *Unknown*, not zero.

---

### 3.3 Data Quality: Over Two-Thirds of Records Lack Economic Loss Data

![Figure 3: Missingness in core analytical fields](figures/03_missingness.png)

Completeness varies widely across the four primary analytical fields:

| Core Field | Observed Records | Missing Records | Missing Share |
| --- | --- | --- | --- |
| Total Deaths | 10,008 | 4,321 | 30.16% |
| Total Affected | 10,771 | 3,558 | 24.83% |
| Total Damages ('000 US$) | 4,783 | 9,546 | 66.62% |
| Start Month | 14,063 | 266 | 1.86% |

Start month is nearly complete (98.14%), deaths and affected counts are missing in roughly 25%–30% of rows, and economic loss is missing in **66.62%** of records—leaving 4,783 observed records for monetary analysis. Frequency patterns and monetary patterns therefore rest on very different sample sizes, and without evidence that missingness is random, mean imputation would distort totals.

---

### 3.4 Loss Concentration: ~10% of Observed Records Drive 80% of Reported Losses

![Figure 4: Concentration of reported economic loss](figures/04_loss_concentration.png)

Ranking the 4,783 observed-loss records from largest to smallest reveals a steep Pareto curve: the top **486 records** (**10.16%** of observed-loss records) account for **80%** of all reported economic damage.

In a distribution this heavily right-skewed, arithmetic averages are pulled upward by a handful of extreme events, making concentration curves and quantiles far more informative. Because the denominator is the observed-loss sample (including recorded zeros, excluding missing values), this result describes reported losses rather than all unobserved global damages.

---

### 3.5 Annual Loss vs. Coverage: Interpreting Spikes in Context

![Figure 5: Annual reported economic loss and loss coverage](figures/05_loss_and_coverage.png)

Viewing annual nominal losses alongside reporting coverage highlights two important dynamics. First, annual totals are punctuated by sharp tail-driven spikes—peaking in **2011** (USD 364.10B) and **2017** (USD 326.08B)—consistent with the concentrated loss distribution above. Second, annual reporting coverage fluctuates substantially, dropping to **16.06% in 2019**.

Pairing the two panels guards against misinterpretation: a lower reported total in a low-coverage year does not prove lighter real-world impact, and nominal dollar growth across decades reflects price levels and asset growth as well as hazard activity.

---

### 3.6 Calendar Months: Bimodal Global Peaks in January and July–August

![Figure 6: Country-impact records by start month](figures/06_calendar_month.png)

Across 14,063 valid-month records, **January** (1,591 records) ranks highest, followed closely by **August** (1,490) and **July** (1,476):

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

Breaking down January shows that its peak is driven jointly by **storms** (382), **floods** (372), and **epidemics** (352), rather than a single weather phenomenon. Because Northern and Southern Hemisphere seasons are inverted—and slow-onset hazards follow different start-month conventions—global monthly totals serve best as a starting point for regional and hazard-specific breakdowns.

---

### 3.7 Geography × Hazard Matrix: Distinct Continental Profiles

![Figure 7: Disaster type by continent](figures/07_type_continent.png)

Cross-tabulating hazard types against continents reveals sharp regional differences: **Asian floods** (2,103 records) form the largest single cell worldwide, **African epidemics** (856 records) stand out sharply in Africa's profile, and **European extreme temperatures** (272 records) reflect temperate-zone vulnerability.

| Continent | Records | Record Share | Reported Loss Share | Loss Coverage |
| --- | --- | --- | --- | --- |
| Asia | 5,675 | 39.60% | 43.51% | 37.60% |
| Americas | 3,421 | 23.87% | 41.87% | 38.97% |
| Africa | 2,763 | 19.28% | 1.01% | 10.64% |
| Europe | 1,821 | 12.71% | 10.98% | 39.32% |
| Oceania | 649 | 4.53% | 2.64% | 47.15% |

Asia and the Americas together account for over 85% of reported nominal losses, while Africa represents just 1.01%—yet Africa's loss coverage is only **10.64%**, far below every other continent. That contrast underscores why low reported dollar totals cannot be equated with low economic vulnerability.

---

### 3.8 Country Rankings: Count Leaders vs. Monetary Loss Leaders

![Figure 8: Top ten countries by record count](figures/08_country_records.png)

> 💡 For the top 20 countries with exact hover figures and coverage shading, download and open the offline interactive chart [08_country_explorer.html](figures/08_country_explorer.html).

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

By record count, the **United States** (920), **China** (895), and **India** (645) lead globally. By reported economic loss, however, the top three shift to the **United States**, **China**, and **Japan**, together accounting for **62.12%** of all reported damages. Japan ranks seventh in record count yet third in total loss, illustrating how high asset density amplifies single-event financial impact. Because these totals are not normalized by land area, population, or GDP, they reflect absolute documented scale rather than a "most dangerous countries" index.

---

## 4. Discussion and Future Directions

1. **Separate recurring hazards from tail catastrophes**: Floods and storms drive day-to-day operational frequency, while the top 10% of observed-loss records account for 80% of reported economic damage. Risk monitoring should track both dimensions separately rather than relying on averages.
2. **Keep coverage visible in every comparison**: With two-thirds of economic loss values missing—and stark regional disparities—any dashboard or country comparison should pair monetary totals with reporting coverage, or compare regions within similar coverage tiers.
3. **Move toward exposure-normalized risk rates**: Answering "where is per-capita or GDP-adjusted risk highest?" or "are real losses rising?" requires joining external denominators—such as World Bank population, GDP, capital stock, and verified constant-price deflators.

---

## 5. Conclusion

Across 14,329 country-level disaster records from 1970–2020, global disaster documentation shows a clear structural pattern: floods and storms lead in volume, Asia records the highest number of impacts, and reported economic losses are heavily concentrated at both the individual-record and country levels. At the same time, 66.62% economic loss missingness, uneven regional coverage, and nominal dollar reporting define clear interpretive boundaries—these findings accurately describe the structure of documented global impacts, while cross-country risk rankings and causal conclusions require exposure normalization and more complete underlying data.
