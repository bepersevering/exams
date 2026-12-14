"""
合规过滤器：所有对外内容（付费/公开）发布前必过此闸。

依据：证监会多局 2026 警示案例——无证券投资咨询资格，
有偿提供个股分析预测、买卖时机推荐即属非法荐股。
本模块只做机械检测，不作价值判断；命中红线则拦截，不合格不发布。
"""

from .config import BANNED_WORDS


class ComplianceError(Exception):
    """内容命中合规红线，禁止发布。"""

    def __init__(self, hits: list[tuple[str, str]]):
        self.hits = hits
        detail = "、".join(f"「{word}」(位置{pos})" for word, pos in hits)
        super().__init__(f"命中合规红线，禁止发布：{detail}")


def scan(text: str, extra_banned: list[str] | None = None) -> list[tuple[str, str]]:
    """
    扫描文本中的红线词。
    返回 [(词, 上下文片段)]；命中任一即应拦截。
    """
    banned = list(BANNED_WORDS) + list(extra_banned or [])
    hits = []
    for word in banned:
        start = 0
        while True:
            idx = text.find(word, start)
            if idx == -1:
                break
            snippet = text[max(0, idx - 12): idx + len(word) + 12].replace("\n", " ")
            hits.append((word, snippet))
            start = idx + len(word)
    return hits


def assert_clean(text: str, extra_banned: list[str] | None = None) -> None:
    """断言文本干净；不干净则抛 ComplianceError。发布前调用。"""
    hits = scan(text, extra_banned)
    if hits:
        raise ComplianceError(hits)


def is_clean(text: str, extra_banned: list[str] | None = None) -> bool:
    return len(scan(text, extra_banned)) == 0
