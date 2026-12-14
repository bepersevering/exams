"""
日报生成器：只输出客观数据面板，不含任何观点/建议。
所有产物在写出前强制过合规闸。

样例数据会带醒目水印，防止假数据被当作真实行情对外发布。
"""

import csv
import io
from collections import defaultdict
from datetime import date, timedelta

from .compliance import assert_clean
from .datasource import DataSource
from .percentile import enrich

# 免责声明：每份报告顶部固定带上
DISCLAIMER = (
    "> 声明：本内容仅整理公开市场数据，提供 PE/PB 历史分位统计，"
    "不含任何个股观点或价格判断，不构成投资建议。"
    "发布者无证券投资咨询资格，不提供有偿投资咨询。"
    "数据可能有延迟，以交易所官方数据为准。"
)

# 样例数据水印：真实数据源时不带
SAMPLE_BANNER = (
    "> ⚠️ 【样例数据 · 非真实行情】本文件数值为离线随机生成，仅用于排版预览，"
    "严禁作为真实行情对外发布或销售。接入真实数据后重新生成即自动去除本行。"
)


def build_full_rows(source: DataSource, as_of: date) -> list[dict]:
    rows = [enrich(r) for r in source.fetch_snapshot(as_of)]
    return rows


def _is_sample(source_name: str) -> bool:
    return source_name != "AkshareDataSource"


def _banner(sample: bool) -> str:
    return SAMPLE_BANNER + "\n" if sample else ""


def _table(rows: list[dict]) -> list[str]:
    lines = [
        "| 代码 | 名称 | 产业链 | PE | PE分位 | PB | PB分位 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['code']} | {r['name']} | {r['chain']} | {r['pe']} | "
            f"{r['pe_percentile']}% | {r['pb']} | {r['pb_percentile']}% |"
        )
    return lines


def _bucket_label(p: float) -> str:
    """分位区间标签，纯客观统计口径。"""
    if p < 20:
        return "0-20%"
    if p < 40:
        return "20-40%"
    if p < 60:
        return "40-60%"
    if p < 80:
        return "60-80%"
    return "80-100%"


def render_public(rows: list[dict], as_of: date, top_n: int = 5, sample: bool = False) -> str:
    """公开版：只放分位最低 Top N，用于引流；仍是纯数据。"""
    ordered = sorted(rows, key=lambda r: r["pe_percentile"])[:top_n]
    lines = [
        f"# 算力链估值分位速览（公开版） {as_of.isoformat()}",
        "",
        _banner(sample),
        DISCLAIMER,
        "",
        f"口径：主板 60/00 开头，{len(rows)} 只标的，近 5 年 PE 分位。以下为分位最低 {top_n} 只（纯数据）：",
        "",
    ]
    lines += _table(ordered)
    lines += ["", "全量数据见付费数据站。以上为客观统计，不含任何判断。", ""]
    text = "\n".join(lines)
    assert_clean(text)
    return text


def render_full(rows: list[dict], as_of: date, sample: bool = False) -> str:
    """付费版：全量表格 + 产业链分组 + 分位区间分布。"""
    lines = [
        f"# 算力链估值分位数据站 · 全量日报 {as_of.isoformat()}",
        "",
        _banner(sample),
        DISCLAIMER,
        "",
        f"标的数：{len(rows)}　｜　口径：主板 60/00 开头，近 5 年 PE/PB 分位",
        "",
        "## 一、全量分位面板",
        "",
    ]
    lines += _table(sorted(rows, key=lambda r: (r["chain"], r["pe_percentile"])))
    lines += ["", "## 二、按产业链分组（组内按 PE 分位升序）", ""]

    by_chain = defaultdict(list)
    for r in rows:
        by_chain[r["chain"]].append(r)
    for chain in sorted(by_chain):
        group = sorted(by_chain[chain], key=lambda r: r["pe_percentile"])
        lines.append(f"### {chain}（{len(group)} 只）")
        lines.append("")
        lines += _table(group)
        lines.append("")

    lines += ["## 三、分位区间分布（标的数量统计）", ""]
    buckets = defaultdict(int)
    for r in rows:
        buckets[_bucket_label(r["pe_percentile"])] += 1
    lines.append("| PE 分位区间 | 标的数 |")
    lines.append("|---|---|")
    for label in ["0-20%", "20-40%", "40-60%", "60-80%", "80-100%"]:
        lines.append(f"| {label} | {buckets.get(label, 0)} |")
    lines += [
        "",
        "> 以上为客观统计口径，不含任何观点、判断或操作指引。",
        "",
    ]
    text = "\n".join(lines)
    assert_clean(text)
    return text


def to_csv(rows: list[dict]) -> str:
    """历史数据库：只导出允许的数据字段。"""
    from .config import ALLOWED_FIELDS
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=ALLOWED_FIELDS, extrasaction="ignore")
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    return buf.getvalue()
