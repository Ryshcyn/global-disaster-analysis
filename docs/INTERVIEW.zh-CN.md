# 项目讲解、简历表述与高频面试问答

## 一分钟电梯演讲（中文）

> 这是一个端到端的全球自然灾害数据分析与 BI 看板项目，基于 1970—2020 年约 1.43 万条国家级灾害影响记录。我用 Python 搭建了可复现的数据质量校验与分析管线，并向下游导出了 Power BI 标准星型模型数据表。
>
> 在项目中我重点解决了三个数据陷阱：第一，原始表事件名称缺失率高，必须按唯一国家级记录编号逐行计数并区分“独立事件数”；第二，经济损失缺失率高达 66.6%，绝不能填零，因此我同时计算并可视化了“损失覆盖率”，在帕累托集中度分析中明确以 4,783 条已知损失记录为分母，发现头部 10.2% 的记录贡献了 80% 的已报告损失；第三，为了方便在 Power BI 中做交互式多维下钻，我用 `bi_export.py` 将数据整理为 3 张维度表 + 1 张聚合事实表的星型结构，并保留空值口径。

---

## 简历可直接使用的项目描述

### 中文版（数据分析师 / BI 分析师通用）

**全球自然灾害多维度分析与 Power BI 决策支持｜个人独立项目**
- **数据治理与自动化管线：** 使用 Python（Pandas/NumPy）对 1.46 万条原始灾害记录构建 8 步自动化质量门禁（Schema 校验、`Dis No` 主键与 ISO 后缀一致性校验、1970—2020 统一窗口筛选及 `NaN`/零值隔离），配套 6 项单元测试确保统计口径可复现。
- **多维洞察与帕累托尾部风险建模：** 围绕时空分布、灾种谱系与经济损失集中度开展探索性分析，识别出洪水与风暴占频次主体（63.1%），而头部 10.2% 已知损失记录贡献 80% 已报告金额的长尾特征；通过统一视觉规范输出 9 张出版级图表、离线交互式国家排名及中英文分析报告。
- **Power BI 星型模型对接：** 设计并自动化导出 `dim_calendar`/`dim_geography`/`dim_disaster_type` 与聚合事实表 `fact_disaster_summary`（保留空值口径），支持在 Power BI Desktop 中直接建模关联与搭建多维交互看板。

### English Version (Data Analyst / BI Analyst Resume)

**Global Natural Disaster Analytics & Power BI Semantic Layer | Independent Portfolio Project**
- **End-to-End Python ETL & QA:** Built a deterministic Python (`pandas`, `numpy`) validation pipeline for 14,644 historical disaster records enforcing schema checks, ISO-suffix ID integrity, fixed 1970–2020 windowing, and strict `NaN`-vs-zero isolation, verified by 6 automated regression tests.
- **Statistical Profiling & Editorial Visuals:** Uncovered hazard frequency vs. severity divergence (floods/storms = 63.1% of records) and extreme Pareto tail risk (top 10.2% of observed-loss records drive 80% of reported nominal damages); delivered 9 unified publication-grade Matplotlib figures, an offline Plotly explorer, and bilingual analytical case-study reports.
- **Power BI Star Schema Modeling:** Engineered an automated Star Schema export (`src/bi_export.py`) producing three dimension tables and one null-safe aggregated fact table ready for direct relationship modeling and interactive dashboarding in Power BI Desktop.

---

## 高频面试追问与回答要点

1. **为什么 `count()` 和 `size()` 结果不一样？你是怎么避免漏计的？**
   - `count()` 会跳过空值；原始数据中 `Event Name` 缺失超过 70%，若基于名称计数会严重低估灾害频次。因此本项目所有频次聚合统一使用 `size()` 并以唯一主键 `Dis No` 校验。
2. **经济损失缺失高达 66.6%，为什么不填 0 或用均值填补？**
   - 缺失代表“未观测/未报告”，不等于零损失；填零会压低均值并虚增“零损失事件”比例，均值填补则依赖未经验证的随机缺失（MCAR）假设。正确做法是保留 `NaN`，在聚合时用 `sum(min_count=1)` 并同步展示 `Loss Coverage %`。
3. **你在 Power BI 中是如何组织数据表的？为什么不直接导入原始大宽表？**
   - 通过 `src/bi_export.py` 将清洗后的聚合表以标准星型模型（3 张维度表 + 1 张事实表，单向 `1:*` 关系）导出，比直接导入 47 列原始宽表更清爽、筛选联动更快，且全缺失分组在 CSV 中保持为空，与 Python 口径完全一致。
4. **如何把这套方法迁移到互联网或金融业务数据？**
   - 可自然迁移到风控长尾损失分析（帕累托 80/20 头部大单/欺诈定位）、埋点覆盖率审计（类似缺失率监控，防止把低埋点率渠道误判为低转化），以及 Python 预处理 + Power BI 星型模型看板的标准化协作流。
