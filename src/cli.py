"""
CLI 入口：

  python -m src.cli daily              # 生成今日公开版 + 付费版 + CSV
  python -m src.cli daily --real       # 尝试真实数据源（需 akshare + 网络）
  python -m src.cli check "文本"        # 发布前合规检查
  python -m src.cli selfcheck          # 自检：确认过滤器能拦住红线词
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from .compliance import ComplianceError, assert_clean, scan
from .datasource import get_source
from .report import build_full_rows, render_full, render_public, to_csv

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def cmd_daily(as_of: date, prefer_real: bool) -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    source = get_source(prefer_real=prefer_real)
    is_sample = source.__class__.__name__ != "AkshareDataSource"
    mode = "样例数据（离线演示，非真实行情）" if is_sample else "真实数据"
    rows = build_full_rows(source, as_of)

    public_md = render_public(rows, as_of, sample=is_sample)
    full_md = render_full(rows, as_of, sample=is_sample)
    csv_text = to_csv(rows)

    public_path = OUTPUT_DIR / f"public_{as_of.isoformat()}.md"
    full_path = OUTPUT_DIR / f"full_{as_of.isoformat()}.md"
    csv_path = OUTPUT_DIR / f"database_{as_of.isoformat()}.csv"
    public_path.write_text(public_md, encoding="utf-8")
    full_path.write_text(full_md, encoding="utf-8")
    csv_path.write_text(csv_text, encoding="utf-8")

    print(f"[OK] 数据源：{mode}")
    print(f"[OK] 标的数：{len(rows)}（全部通过合规闸）")
    print(f"[OK] 公开版：{public_path}")
    print(f"[OK] 付费版：{full_path}")
    print(f"[OK] 数据库：{csv_path}")
    print("[注意] 样例数据仅供跑通流程，不得作为真实行情发布。")
    return 0


def cmd_check(text: str) -> int:
    hits = scan(text)
    if hits:
        print(f"[拦截] 命中 {len(hits)} 处红线：")
        for word, snippet in hits:
            print(f"  - 「{word}」...{snippet}...")
        return 1
    print("[通过] 未命中红线词。")
    return 0


def cmd_selfcheck() -> int:
    bad = "这只股票强烈推荐，建议买入，目标价 20 元。"
    try:
        assert_clean(bad)
    except ComplianceError as exc:
        print(f"[OK] 红线文本被正确拦截：{exc.hits[0][0]}")
    else:
        print("[FAIL] 红线文本未被拦截！")
        return 1

    good = "截至今日，该标的 PE 分位 12%，PB 分位 8%。"
    try:
        assert_clean(good)
    except ComplianceError:
        print("[FAIL] 合规文本被误拦截！")
        return 1
    print("[OK] 合规文本正常通过。")
    print("[OK] 自检通过。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="算力链估值分位数据站")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_daily = sub.add_parser("daily", help="生成今日报告")
    p_daily.add_argument("--real", action="store_true", help="尝试真实数据源")

    p_check = sub.add_parser("check", help="检查文本合规")
    p_check.add_argument("text", help="待检查文本")

    sub.add_parser("selfcheck", help="自检合规过滤器")

    args = parser.parse_args()
    if args.cmd == "daily":
        return cmd_daily(date.today(), args.real)
    if args.cmd == "check":
        return cmd_check(args.text)
    if args.cmd == "selfcheck":
        return cmd_selfcheck()
    return 2


if __name__ == "__main__":
    sys.exit(main())
