# 数据说明与复现指南

## 数据来源与快照

本项目使用的历史数据文件为 `1970-2021_DISASTERS.csv`（共 14,644 行、47 列）。由于 2021 年记录的完整性未经确认，全部分析统一采用 **1970—2020 年**作为固定窗口。输入文件的 SHA-256 指纹保存在 `reports/summary.json`，可用于核对数据版本是否一致。

数据来源登记为 Kaggle 的 [ALL NATURAL DISASTERS 1900-2021 / EOSDIS](https://www.kaggle.com/datasets/brsdincer/all-natural-disasters-19002021-eosdis)，字段结构与 [EM-DAT 历史公开表](https://doc.emdat.be/docs/data-structure-and-content/emdat-public-table/)一致。

## 本地运行方式

1. 按来源平台条款获取兼容的历史 CSV 文件。
2. 将文件放置于 `data/raw/1970-2021_DISASTERS.csv`。
3. 在仓库根目录执行 `python -m src.run`（或通过 `python -m src.run --input /path/to/file.csv` 指定路径）。

若使用其他年份或新版 EM-DAT 数据，需先核对字段名称与年度覆盖情况，再调整代码中的固定窗口。

## 记录粒度

记录编号 `Dis No` 格式为 `年份-事件序号-三位国家代码`（例如 `1970-0013-ARG`）。每一行代表一次灾害在单个国家造成的影响，同一场跨国灾害可能对应多行。本项目的频次指标统一按国家级影响记录行数计算，去除国家后缀后的事件编号（`Event_ID`）仅作粒度核验参考。

## 核心字段字典

| 字段 | 说明与处理方式 |
| --- | --- |
| `Dis No` | 国家级影响记录编号，窗口内必须非空且唯一 |
| `Year` | 发生年份，全部分析统一按此筛选 1970—2020 |
| `Country` / `ISO` | 国家或地区名称及三位代码，沿用历史快照 |
| `Continent` | 所属大洲，沿用来源分类 |
| `Disaster Type` | 灾害类型，去除首尾空白后保留原始分类 |
| `Start Month` | 1—12 的整数；未知保留为空，非法值置空并单独计数 |
| `Total Deaths` | 已报告死亡人数，未知不填零 |
| `Total Affected` | 已报告受影响人数，未知不填零 |
| `Total Damages ('000 US$)` | 已报告名义经济损失（单位：千美元），未知不填零 |

## 数据分发说明

原始 CSV 与逐行清洗结果不纳入 Git 跟踪或公开压缩包；仓库仅保留代码、汇总表、图表与分析报告。第三方数据的使用与再分发遵循其原始条款：

- [EM-DAT 数据库核心结构](https://doc.emdat.be/docs/data-structure-and-content/core-structure-of-the-database/)
- [EM-DAT 公开表字段说明](https://doc.emdat.be/docs/data-structure-and-content/emdat-public-table/)
- [EM-DAT 缺失数据说明](https://files.emdat.be/docs/20240725%20Caveat%20of%20missing%20data%20in%20EM-DAT.pdf)
- [EM-DAT 常见问题与使用条款](https://doc.emdat.be/docs/additional-resources-and-tutorials/faq/)
