"""估值分位计算：当前值在历史序列中的百分位（0-100）。"""

from bisect import bisect_left


def percentile_rank(series: list[float], current: float) -> float:
    """
    当前值小于等于历史序列中多少比例的数值。
    返回 0-100，越低代表估值越处于历史低位。
    """
    if not series:
        raise ValueError("历史序列不能为空")
    clean = sorted(x for x in series if x is not None and x > 0)
    if not clean:
        raise ValueError("历史序列中没有有效正值")
    return round(bisect_left(clean, current) / len(clean) * 100, 1)


def enrich(row: dict) -> dict:
    """给单条快照补充 PE/PB 分位字段，仅输出客观数据。"""
    out = {
        "code": row["code"],
        "name": row["name"],
        "chain": row["chain"],
        "pe": round(row["pe"], 2),
        "pb": round(row["pb"], 2),
        "pe_percentile": percentile_rank(row["pe_series"], row["pe"]),
        "pb_percentile": percentile_rank(row["pb_series"], row["pb"]),
    }
    return out
