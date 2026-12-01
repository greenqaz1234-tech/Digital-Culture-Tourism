"""算法辅助模块：多目标优化 + 文化匹配。

本模块提供行程规划中使用的评分与匹配函数：

1. 多目标优化 :func:`score_resource` —— 将“体验质量、热度、文化匹配度”
   加权融合为单一评分，用于资源排序与智能推荐（线路优化由 genetic 模块
   的改进遗传算法完成，评分结果作为其适应度函数的输入）。
2. 文化匹配度 :func:`cultural_match` —— 衡量资源标签与用户兴趣偏好、
   目的地非遗/特色属性的契合程度，支撑个性化推荐。

所有函数均为纯函数，不依赖 Flask 上下文，便于单元测试与复用。
"""

from __future__ import annotations

from typing import Any, Sequence

# 具有文化/非遗属性的标签集合，用于文化匹配度加成
HERITAGE_TAGS: set[str] = {"非遗", "技艺", "民俗", "历史", "艺术", "手作", "传统"}

# 适合晚间安排的标签集合（行程规划时用于“晚上”时段）
NIGHT_TAGS: set[str] = {"夜游", "美食", "街巷", "夜景", "夜市"}


def food_tier(tags: Sequence[str] | None = None, category: str | None = None) -> float:
    """返回资源是否为美食（0.3 = 美食，0.0 = 非美食），用于多目标评分与模型特征。"""
    tag_set = {str(t).strip() for t in (tags or []) if str(t).strip()}
    cat = str(category or "").strip()
    if cat == "美食" or "美食" in tag_set:
        return 0.3
    return 0.0


def cultural_match(
    tags: Sequence[str] | None,
    interests: Sequence[str] | None = None,
    destination: str | None = None,
) -> float:
    """计算资源与用户兴趣/目的地文化属性的匹配度，返回 [0, 1] 区间浮点数。

    匹配度由两部分构成：
    - 兴趣匹配：资源标签与用户兴趣标签的重合度（占 0.6 权重）；
    - 文化加成：资源本身带有非遗/民俗/历史等文化标签时给固定加成（占 0.4 权重）。
    """
    tag_set = {str(t).strip() for t in (tags or []) if str(t).strip()}
    if not tag_set:
        return 0.0

    score = 0.0
    if interests:
        interest_set = {str(i).strip() for i in interests if str(i).strip()}
        if interest_set:
            overlap = len(tag_set & interest_set) / len(interest_set)
            score += overlap * 0.6

    if tag_set & HERITAGE_TAGS:
        score += 0.4

    return round(min(1.0, score), 3)


def score_resource(
    resource: dict[str, Any],
    interests: Sequence[str] | None = None,
    destination: str | None = None,
    *,
    w_quality: float = 0.4,
    w_heat: float = 0.2,
    w_culture: float = 0.4,
) -> float:
    """多目标综合评分，返回 [0, 1] 区间浮点数。

    评分 = 体验质量(评分 rating) + 热度(heat) + 文化匹配度(cultural_match)
    的加权和，体现“体验最大化 + 热度考量 + 文化匹配度提升”的多目标优化思想。
    """
    try:
        rating = float(resource.get("rating") or 0.0)
    except (TypeError, ValueError):
        rating = 0.0
    try:
        heat = float(resource.get("heat") or 0.0)
    except (TypeError, ValueError):
        heat = 0.0

    quality = min(1.0, rating / 5.0)          # 0~1
    popularity = min(1.0, heat / 100.0)       # 0~1
    culture = cultural_match(resource.get("tags"), interests, destination)

    score = w_quality * quality + w_heat * popularity + w_culture * culture
    return round(score, 4)


def has_night_tag(tags: Sequence[str] | None) -> bool:
    """判断资源是否适合晚间安排（夜游/美食/街巷等）。"""
    tag_set = {str(t).strip() for t in (tags or []) if str(t).strip()}
    return bool(tag_set & NIGHT_TAGS)
