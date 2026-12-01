"""景点权重模型：基于信息熵的客观赋权（熵权法）。

核心思想
--------
景点权重不再依赖主观公式或拟合自造标签的神经网络，而是由各指标在候选
景点池中的离散程度（信息熵）客观确定：

- 某指标在各景点间差异越大，包含的信息量越大，权重越高；
- 差异越小（信息越少），权重越低，理论上趋近于 0。

方法出处：Shannon 信息熵（1948）在综合评价中的应用，是中文多指标综合评价
中最常用的客观赋权法之一。纯 Python 标准库实现，无需训练、无需标签，对
候选池在线计算一次即可得到每个景点的客观权重。
"""

from __future__ import annotations

import math
from typing import Any, Sequence

from optimizer import HERITAGE_TAGS, cultural_match, food_tier

# 指标列（均为收益型指标：数值越大，景点越值得推荐）
INDICATORS: list[dict[str, str]] = [
    {"key": "rating", "label": "体验质量（评分）"},
    {"key": "heat", "label": "人气热度"},
    {"key": "culture", "label": "文化匹配度"},
    {"key": "heritage", "label": "非遗属性"},
    {"key": "food", "label": "美食属性"},
]


def _indicator_row(
    resource: dict[str, Any],
    destination: str | None,
    interests: Sequence[str] | None,
) -> list[float]:
    """把一个景点映射为一行指标值（原始量纲，熵权法内部再做归一化）。"""
    try:
        rating = float(resource.get("rating") or 0.0)
    except (TypeError, ValueError):
        rating = 0.0
    try:
        heat = float(resource.get("heat") or 0.0)
    except (TypeError, ValueError):
        heat = 0.0

    tags = resource.get("tags") or []
    tag_set = {str(t).strip() for t in tags if str(t).strip()}
    culture = cultural_match(tags, interests, destination)
    is_heritage = 1.0 if (tag_set & HERITAGE_TAGS) else 0.0
    is_food = 1.0 if food_tier(tags, resource.get("category")) > 0.0 else 0.0

    return [rating, heat, culture, is_heritage, is_food]


def _normalize_col(col: list[float]) -> tuple[list[float], bool]:
    """min-max 归一化（收益型）；零方差列返回全 0 并标记 no_variance=True。"""
    mn = min(col)
    mx = max(col)
    if mx - mn < 1e-12:
        return [0.0] * len(col), True
    return [(x - mn) / (mx - mn) for x in col], False


def _column_entropy(probs: list[float]) -> float:
    """信息熵 e_j = -sum(p ln p) / ln(n)，p=0 时该项贡献 0。"""
    n = len(probs)
    if n <= 1:
        return 0.0
    acc = 0.0
    for p in probs:
        if p > 1e-12:
            acc -= p * math.log(p)
    return acc / math.log(n)


def entropy_weights(
    pool: list[dict[str, Any]],
    destination: str | None = None,
    interests: Sequence[str] | None = None,
) -> dict[str, Any]:
    """对候选景点池做熵权法客观赋权。

    返回
    ----
    {
        "weights": {resource_id: 客观权重(0-1)},
        "indicator_weights": {指标名: 权重(0-1)}，用于管理端展示,
        "n": 候选景点数,
    }
    """
    n = len(pool)
    if n == 0:
        return {"weights": {}, "indicator_weights": {}, "n": 0}

    m = len(INDICATORS)
    matrix = [_indicator_row(r, destination, interests) for r in pool]

    # 1) 逐列 min-max 归一化
    norm_cols: list[list[float]] = []
    no_var: list[bool] = []
    for j in range(m):
        col = [matrix[i][j] for i in range(n)]
        nc, is_const = _normalize_col(col)
        norm_cols.append(nc)
        no_var.append(is_const)

    # 2) 逐列信息熵与差异系数
    entropies: list[float] = []
    for j in range(m):
        if no_var[j]:
            entropies.append(1.0)  # 零方差 → 无信息，熵取最大 1
            continue
        s = sum(norm_cols[j])
        if s < 1e-12:
            entropies.append(1.0)
            continue
        probs = [norm_cols[j][i] / s for i in range(n)]
        entropies.append(_column_entropy(probs))

    diff = [1.0 - e for e in entropies]  # 差异系数（信息量）
    dsum = sum(diff)
    if dsum < 1e-12:
        w = [1.0 / m for _ in range(m)]  # 全部无差异时的退化：等权
    else:
        w = [d / dsum for d in diff]

    # 3) 加权得分（已落在 [0,1]），即为客观权重
    weights: dict[str, float] = {}
    for i, r in enumerate(pool):
        score = sum(w[j] * norm_cols[j][i] for j in range(m))
        rid = str(r.get("resource_id") or f"res_{i}")
        weights[rid] = round(min(1.0, max(0.0, score)), 4)

    indicator_weights = {INDICATORS[j]["label"]: round(w[j], 4) for j in range(m)}
    return {"weights": weights, "indicator_weights": indicator_weights, "n": n}
