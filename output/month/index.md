# 30 天发布排期表

起始：2026-12-15　｜　天数：30　｜　数据源：样例（带水印，禁止发布）

> 样例数据仅供排版预览。接入真实数据源后加 `--real` 重新生成，水印自动去除。

| 日期 | 公开版（引流） | 付费版（星球） | 数据库 |
|---|---|---|---|
| 2026-12-15 | public_2026-12-15.md | full_2026-12-15.md | database_2026-12-15.csv |
| 2026-12-16 | public_2026-12-16.md | full_2026-12-16.md | database_2026-12-16.csv |
| 2026-12-17 | public_2026-12-17.md | full_2026-12-17.md | database_2026-12-17.csv |
| 2026-12-18 | public_2026-12-18.md | full_2026-12-18.md | database_2026-12-18.csv |
| 2026-12-19 | public_2026-12-19.md | full_2026-12-19.md | database_2026-12-19.csv |
| 2026-12-20 | public_2026-12-20.md | full_2026-12-20.md | database_2026-12-20.csv |
| 2026-12-21 | public_2026-12-21.md | full_2026-12-21.md | database_2026-12-21.csv |
| 2026-12-22 | public_2026-12-22.md | full_2026-12-22.md | database_2026-12-22.csv |
| 2026-12-23 | public_2026-12-23.md | full_2026-12-23.md | database_2026-12-23.csv |
| 2026-12-24 | public_2026-12-24.md | full_2026-12-24.md | database_2026-12-24.csv |
| 2026-12-25 | public_2026-12-25.md | full_2026-12-25.md | database_2026-12-25.csv |
| 2026-12-26 | public_2026-12-26.md | full_2026-12-26.md | database_2026-12-26.csv |
| 2026-12-27 | public_2026-12-27.md | full_2026-12-27.md | database_2026-12-27.csv |
| 2026-12-28 | public_2026-12-28.md | full_2026-12-28.md | database_2026-12-28.csv |
| 2026-12-29 | public_2026-12-29.md | full_2026-12-29.md | database_2026-12-29.csv |
| 2026-12-30 | public_2026-12-30.md | full_2026-12-30.md | database_2026-12-30.csv |
| 2026-12-31 | public_2026-12-31.md | full_2026-12-31.md | database_2026-12-31.csv |
| 2027-01-01 | public_2027-01-01.md | full_2027-01-01.md | database_2027-01-01.csv |
| 2027-01-02 | public_2027-01-02.md | full_2027-01-02.md | database_2027-01-02.csv |
| 2027-01-03 | public_2027-01-03.md | full_2027-01-03.md | database_2027-01-03.csv |
| 2027-01-04 | public_2027-01-04.md | full_2027-01-04.md | database_2027-01-04.csv |
| 2027-01-05 | public_2027-01-05.md | full_2027-01-05.md | database_2027-01-05.csv |
| 2027-01-06 | public_2027-01-06.md | full_2027-01-06.md | database_2027-01-06.csv |
| 2027-01-07 | public_2027-01-07.md | full_2027-01-07.md | database_2027-01-07.csv |
| 2027-01-08 | public_2027-01-08.md | full_2027-01-08.md | database_2027-01-08.csv |
| 2027-01-09 | public_2027-01-09.md | full_2027-01-09.md | database_2027-01-09.csv |
| 2027-01-10 | public_2027-01-10.md | full_2027-01-10.md | database_2027-01-10.csv |
| 2027-01-11 | public_2027-01-11.md | full_2027-01-11.md | database_2027-01-11.csv |
| 2027-01-12 | public_2027-01-12.md | full_2027-01-12.md | database_2027-01-12.csv |
| 2027-01-13 | public_2027-01-13.md | full_2027-01-13.md | database_2027-01-13.csv |

## 每周固定动作

- 每周一：在星球发当周 7 天 `database_*.csv` 汇总的可下载数据库
- 每月 1 日：更新产业链传导图谱（见 docs/产业链图谱.md）

## 发布前必做

1. 确认已接入真实数据源（`--real`），样例版本严禁发布
2. 每份文案跑过 `python -m src.cli check "文案"`
3. 星球置顶免责声明（templates/02-免责声明.md）
