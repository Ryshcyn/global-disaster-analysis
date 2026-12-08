# Power BI 仪表盘与星型数据表说明

本目录用于存放基于本项目数据制作的 Power BI 看板文件（`.pbix`）及配套说明。

![高管总览仪表盘布局预览](../reports/figures/00_executive_dashboard.png)

## 1. 已准备好的 Power BI 数据表（`reports/bi/`）

运行 `python -m src.run` 会自动输出 4 张清洗完毕、可直接导入 Power BI Desktop 的标准星型模型 CSV 表：

- **`fact_disaster_summary.csv`（事实表）**：按 `year × iso × disaster_type_id` 汇总的记录数、有损失记录数、已报告经济损失（千美元）与死亡人数；全缺失分组保留为空值。
- **`dim_calendar.csv`（时间维度表）**：年份、所属年代（`decade_label`）。
- **`dim_geography.csv`（地理维度表）**：国家代码（`iso`）、国家/地区名称（`country`）与所属大洲（`continent`）。
- **`dim_disaster_type.csv`（灾种维度表）**：灾害类型编号（`disaster_type_id`）、具体灾害类型与灾害大类（`hazard_group`）。

```mermaid
erDiagram
    dim_calendar ||--o{ fact_disaster_summary : "year (1:*)"
    dim_geography ||--o{ fact_disaster_summary : "iso (1:*)"
    dim_disaster_type ||--o{ fact_disaster_summary : "disaster_type_id (1:*)"
```

## 2. 在 Power BI Desktop 中制作与保存 `.pbix`

1. 打开 Power BI Desktop，点击 **获取数据 → 文本/CSV**，依次导入 `reports/bi/` 下的 4 张表。
2. 切换到左侧 **模型视图**，确认 3 张维度表分别通过 `year`、`iso`、`disaster_type_id` 连接到 `fact_disaster_summary`（一对多关系）。
3. 回到 **报表视图**，参考上方总览图拖拽制作 KPI 卡片、年度趋势折线图、灾种条形图、年度损失与覆盖率组合图及大洲/年代切片器。
4. 将制作好的文件保存为 `powerbi/global_disaster_dashboard.pbix`（也可将最终看板截图替换 `reports/figures/00_executive_dashboard.png`）。
