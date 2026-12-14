# 算力链估值分位数据站

把已有的 6-Agent 量化系统变成一个人可运营的数据订阅产品。**只卖数据，不卖建议。**

## 快速开始

```bash
# 1. 自检合规过滤器
python -m src.cli selfcheck

# 2. 生成今日报告（离线样例数据，先跑通流程）
python -m src.cli daily

# 3. 发布任何文案前先检查
python -m src.cli check "你的文案"

# 4. 跑单测
python -m pytest -q
```

产物在 `output/`：公开版、付费版、CSV 数据库。

## 文档

- [完整方案](docs/完整方案.md) — 合规边界、产品定义、定价收款、获客、30 天清单、上线检查
- [文案模板](templates/) — 星球简介、免责声明、每日速览、早鸟私信，可直接复制

## 结构

```
src/
  config.py       39 标的 + 6 产业链 + 红线词表（请替换为你的真实标的）
  datasource.py   数据源：样例（离线）/ akshare（真实）
  percentile.py   PE/PB 历史分位计算
  compliance.py   合规过滤器（发布前必过）
  report.py       日报生成（公开版/付费版/CSV）
  cli.py          命令行入口
tests/            单测
output/           生成的报告（gitignore）
```

## 上线前必做

1. 替换 `src/config.py` 的 `SAMPLE_TICKERS` 为你的真实 39 标的
2. 用你 6-Agent 的数据管道替换 `AkshareDataSource`，确保口径一致
3. 所有对外文案跑过 `python -m src.cli check`

## 合规声明

本项目为数据整理工具，不构成投资建议，不提供证券投资咨询服务。
使用者须自行确保对外发布内容符合当地法律法规。
