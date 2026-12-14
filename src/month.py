"""
满月内容批量生成器：一次性生成 30 天的公开版 + 付费版日报。

用法：
  python -m src.month                      # 从今天起 30 天（样例数据，带水印）
  python -m src.month --start 2026-12-15   # 指定起始日
  python -m src.month --real               # 用真实数据源（需 akshare + 网络，无水印）

输出目录：output/month/
  public/  —— 每天公开版（发公众号/雪球引流）
  full/    —— 每天付费版（发星球）
  index.md —— 30 天发布排期表

注意：样例数据为离线随机生成，严禁当真实行情发布。
"""

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

from .datasource import get_source
from .report import build_full_rows, render_full, render_public, to_csv

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "month"


def generate(start: date, days: int, prefer_real: bool) -> dict:
    source = get_source(prefer_real=prefer_real)
    is_sample = source.__class__.__name__ != "AkshareDataSource"
    sample = is_sample

    pub_dir = OUT / "public"
    full_dir = OUT / "full"
    data_dir = OUT / "database"
    for d in (pub_dir, full_dir, data_dir):
        d.mkdir(parents=True, exist_ok=True)

    index_lines = [
        "# 30 天发布排期表",
        "",
        f"起始：{start.isoformat()}　｜　天数：{days}　｜　数据源：{'样例（带水印，禁止发布）' if sample else '真实'}",
        "",
        "> 样例数据仅供排版预览。接入真实数据源后加 `--real` 重新生成，水印自动去除。",
        "",
        "| 日期 | 公开版（引流） | 付费版（星球） | 数据库 |",
        "|---|---|---|---|",
    ]

    for i in range(days):
        day = start + timedelta(days=i)
        rows = build_full_rows(source, day)
        pub = render_public(rows, day, sample=sample)
        full = render_full(rows, day, sample=sample)
        csv_text = to_csv(rows)

        pub_path = pub_dir / f"public_{day.isoformat()}.md"
        full_path = full_dir / f"full_{day.isoformat()}.md"
        csv_path = data_dir / f"database_{day.isoformat()}.csv"
        pub_path.write_text(pub, encoding="utf-8")
        full_path.write_text(full, encoding="utf-8")
        csv_path.write_text(csv_text, encoding="utf-8")

        index_lines.append(
            f"| {day.isoformat()} | public_{day.isoformat()}.md | "
            f"full_{day.isoformat()}.md | database_{day.isoformat()}.csv |"
        )

    index_lines += [
        "",
        "## 每周固定动作",
        "",
        "- 每周一：在星球发当周 7 天 `database_*.csv` 汇总的可下载数据库",
        "- 每月 1 日：更新产业链传导图谱（见 docs/产业链图谱.md）",
        "",
        "## 发布前必做",
        "",
        "1. 确认已接入真实数据源（`--real`），样例版本严禁发布",
        "2. 每份文案跑过 `python -m src.cli check \"文案\"`",
        "3. 星球置顶免责声明（templates/02-免责声明.md）",
        "",
    ]
    (OUT / "index.md").write_text("\n".join(index_lines), encoding="utf-8")

    return {
        "days": days,
        "sample": sample,
        "public": len(list(pub_dir.glob("public_*.md"))),
        "full": len(list(full_dir.glob("full_*.md"))),
        "database": len(list(data_dir.glob("database_*.csv"))),
        "out": str(OUT),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 30 天日报内容包")
    parser.add_argument("--start", default=date.today().isoformat(), help="起始日期 YYYY-MM-DD，默认今天")
    parser.add_argument("--days", type=int, default=30, help="生成天数，默认 30")
    parser.add_argument("--real", action="store_true", help="用真实数据源（需 akshare + 网络）")
    args = parser.parse_args()

    try:
        start = date.fromisoformat(args.start)
    except ValueError as exc:
        print(f"[FAIL] 日期格式错误：{exc}")
        return 2

    result = generate(start, args.days, args.real)
    print(f"[OK] 生成 {result['days']} 天内容包：{result['out']}")
    print(f"  公开版 {result['public']} 份 / 付费版 {result['full']} 份 / 数据库 {result['database']} 份")
    if result["sample"]:
        print("[警告] 数据源为样例，全部文件带水印，严禁当真实行情发布。")
        print("[提示] 接入真实数据后运行：python -m src.month --real")
    return 0


if __name__ == "__main__":
    sys.exit(main())
