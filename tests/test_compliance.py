"""合规过滤器与分位计算单测。运行：python -m pytest -q"""

import pytest

from src.compliance import ComplianceError, assert_clean, is_clean, scan
from src.percentile import percentile_rank


def test_banned_word_detected():
    hits = scan("这只股票推荐大家买入")
    words = {w for w, _ in hits}
    assert "推荐" in words
    assert "买入" in words


def test_clean_text_passes():
    assert is_clean("截至今日 PE 分位 12%，PB 分位 8%。")


def test_assert_clean_raises():
    with pytest.raises(ComplianceError):
        assert_clean("目标价 20 元，建议加仓")


def test_percentile_rank():
    series = [10, 20, 30, 40, 50]
    assert percentile_rank(series, 30) == 40.0
    assert percentile_rank(series, 10) == 0.0
    assert percentile_rank(series, 50) == 80.0


def test_percentile_ignores_invalid():
    assert percentile_rank([10, None, -5, 20], 20) == 50.0
