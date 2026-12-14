"""
日报生成器：只输出客观数据面板，不含任何观点/建议。
所有产物在写出前强制过合规闸。
"""

import csv
import io
from datetime import date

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


def build_full_rows(source: DataSource, as_of: date) -> list[dict]:
    rows = [enrich(r) for r in source.fetch_snapshot(as_of)]
    return rows


def render_public(rows: list[dict], as_of: date, top_n: int = 5) -> str:
    """公开版：只放分位最低 Top N，用于引流；仍是纯数据。"""
    ordered = sorted(rows, key=lambda r: r["pe_percentile"])[:top_n]
    lines = [
        f"# 算力链估值分位速览（公开版） {as_of.isoformat()}",
        "",
        DISCLAIMER,
        "",
        f"口径：主板 60/00 开头，{len(rows)} 只标的，近 5 年 PE 分位。以下为分位最低 {top_n} 只（纯数据）：",
        "",
        "| 代码 | 名称 | 产业链 | PE | PE分位 | PB | PB分位 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in ordered:
        lines.append(
            f"| {r['code']} | {r['name']} | {r['chain']} | {r['pe']} | "
            f"{r['pe_percentile']}% | {r['pb']} | {r['pb_percentile']}% |"
        )
    lines += ["", "全量数据见付费数据站。以上为客观统计，不含任何判断。", ""]
    text = "\n".join(lines)
    assert_clean(text)
    return text


def render_full(rows: list[dict], as_of: date) -> str:
    """付费版：全量 39 标的数据面板。"""
    lines = [
        f"# 算力链估值分位数据站 · 全量日报 {as_of.isoformat()}",
        "",
        DISCLAIMER,
        "",
        f"标的数：{len(rows)}",
        "",
        "| 代码 | 名称 | 产业链 | PE | PE分位 | PB | PB分位 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['code']} | {r['name']} | {r['chain']} | {r['pe']} | "
            f"{r['pe_percentile']}% | {r['pb']} | {r['pb_percentile']}% |"
        )
    lines.append("")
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
