"""
数据源：优先真实数据（akshare），无网络/未安装时回退到内置确定性样例。

样例数据用固定种子生成，目的只是跑通全流程、验证合规过滤，
绝不可当作真实行情对外发布。
"""

import hashlib
import random
from abc import ABC, abstractmethod
from datetime import date

from .config import SAMPLE_TICKERS


class DataSource(ABC):
    @abstractmethod
    def fetch_snapshot(self, as_of: date) -> list[dict]:
        """返回 [{code, name, chain, pe, pb, pe_series, pb_series}]"""
        raise NotImplementedError


class SampleDataSource(DataSource):
    """离线样例源：同一 code + 日期生成相同数据，便于复现。"""

    def __init__(self, tickers=None):
        self.tickers = tickers or SAMPLE_TICKERS

    @staticmethod
    def _seeded_series(code: str, as_of: date, base: float, n: int = 60) -> list[float]:
        seed = int(hashlib.md5(f"{code}{as_of}".encode()).hexdigest()[:8], 16)
        rng = random.Random(seed)
        series = []
        val = base
        for _ in range(n):
            val = max(1.0, val * (1 + rng.uniform(-0.12, 0.12)))
            series.append(round(val, 2))
        return series

    def fetch_snapshot(self, as_of: date) -> list[dict]:
        rows = []
        for code, name, chain in self.tickers:
            seed = int(hashlib.md5(f"{code}{as_of}".encode()).hexdigest()[:8], 16)
            rng = random.Random(seed)
            pe_base = rng.uniform(8, 80)
            pb_base = rng.uniform(1, 12)
            pe_series = self._seeded_series(code, as_of, pe_base)
            pb_series = self._seeded_series(code + "pb", as_of, pb_base)
            rows.append({
                "code": code,
                "name": name,
                "chain": chain,
                "pe": pe_series[-1],
                "pb": pb_series[-1],
                "pe_series": pe_series,
                "pb_series": pb_series,
            })
        return rows


class AkshareDataSource(DataSource):
    """
    真实数据源（可选）：用 akshare 拉取个股市盈率/市净率历史。
    未安装 akshare 或网络异常时，构造失败或抛错，上层自动回退样例源。

    注意：估值分位算法依赖历史 PE/PB 序列的口径一致性；
    上线前请用你的 6-Agent 现有数据管道替换本类，确保与你既有口径一致。
    """

    def __init__(self, tickers=None, history_years: int = 5):
        self.tickers = tickers or SAMPLE_TICKERS
        self.history_years = history_years

    def fetch_snapshot(self, as_of: date) -> list[dict]:
        try:
            import akshare as ak
        except ImportError as exc:
            raise RuntimeError("未安装 akshare，请 pip install akshare 或使用样例源") from exc

        rows = []
        for code, name, chain in self.tickers:
            df = ak.stock_a_indicator_lg(symbol=code)
            df = df.tail(self.history_years * 250)
            pe_series = [float(x) for x in df["pe_ttm"].tolist() if x and x > 0]
            pb_series = [float(x) for x in df["pb"].tolist() if x and x > 0]
            if not pe_series or not pb_series:
                continue
            rows.append({
                "code": code, "name": name, "chain": chain,
                "pe": pe_series[-1], "pb": pb_series[-1],
                "pe_series": pe_series, "pb_series": pb_series,
            })
        return rows


def get_source(prefer_real: bool = False) -> DataSource:
    """获取数据源：prefer_real=True 时尝试真实源，失败回退样例。"""
    if prefer_real:
        try:
            return AkshareDataSource()
        except Exception:
            return SampleDataSource()
    return SampleDataSource()
