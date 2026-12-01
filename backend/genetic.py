"""改进遗传算法：整条旅游线路优化（核心技术）。

对应计划书《基于改进遗传算法的旅游线路推荐算法模型》：
- 染色体编码：整条线路的景点编号序列
- 适应度函数：综合得分 + 性价比奖励 − 距离惩罚 − 超时惩罚 − 门票惩罚
- 遗传算子：锦标赛选择 + OX 顺序交叉 + 交换变异 + 精英保留
- 输出：Top3 线路（经济型 / 均衡型 / 深度游），按「性价比」与体验深度取向区分

景点「综合得分」融合熵权法输出的客观权重（entropy.entropy_weights），
实现「遗传算法做线路优化 + 熵权法做景点权重」两者结合。
"""

from __future__ import annotations

import random
from typing import Any

from planner import _haversine_km

# 单日可用游览时长（分钟）
DAILY_BUDGET_MINUTES = 480

# 三种推荐模式：靠「性价比」与「深度偏好」区分
# - 经济型：追求最高性价比（花更少的钱买到更好的体验），同时对总票价敏感
# - 均衡型：性价比与体验并重
# - 深度游：弱化性价比与价格、强化文化/质量（更愿意为深度体验花钱）
MODES: list[dict[str, Any]] = [
    {"label": "economy", "title": "经济型", "price_weight": 2.0, "value_weight": 1.5, "depth_bonus": 0.0},
    {"label": "balanced", "title": "均衡型", "price_weight": 1.0, "value_weight": 0.8, "depth_bonus": 0.0},
    {"label": "deep", "title": "深度游", "price_weight": 0.3, "value_weight": 0.2, "depth_bonus": 0.12},
]

# 遗传算法参数（计划书约定）
POP_SIZE = 50
MAX_GENERATIONS = 100
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.1
ELITE_SIZE = 3
TOURNAMENT_K = 3
SEED = 42

# 适应度惩罚系数（量纲对齐：score∈[0,1]，距离=km，超时=分钟，价格=元）
DISTANCE_COEF = 0.02      # 每公里扣 0.02 分
OVERTIME_COEF = 0.002     # 每分钟超时扣 0.002 分
PRICE_COEF = 0.002        # 每元门票扣 0.002 分（再乘模式价格权重）

# 性价比参考票价（元）：性价比 = 体验质量 / (1 + 票价/参考票价)，票价越高性价比越低
PRICE_REFERENCE = 100.0


def _coord(r: dict[str, Any]) -> tuple[float, float] | None:
    """返回 (lat, lng) 坐标；无坐标或 (0,0) 视为缺失。"""
    try:
        lat = float(r.get("lat") or 0)
        lng = float(r.get("lng") or 0)
    except (TypeError, ValueError):
        return None
    if lat == 0 and lng == 0:
        return None
    return (lat, lng)


def _distance_km(a: tuple[float, float] | None, b: tuple[float, float] | None) -> float:
    if a is None or b is None:
        return 0.0
    return _haversine_km(a, b)


def _duration(r: dict[str, Any]) -> int:
    try:
        return max(20, int(r.get("duration_minutes") or 60))
    except (TypeError, ValueError):
        return 60


def _price(r: dict[str, Any]) -> float:
    try:
        return max(0.0, float(r.get("price_from") or 0))
    except (TypeError, ValueError):
        return 0.0


def _quality(r: dict[str, Any]) -> float:
    """体验质量（评分 rating 归一化到 [0,1]），用于深度游的“质量偏好”。"""
    try:
        rating = float(r.get("rating") or 0)
    except (TypeError, ValueError):
        rating = 0.0
    return min(1.0, rating / 5.0)


def value_for_money(r: dict[str, Any]) -> float:
    """性价比：体验质量（_score）相对票价水平的比值，落在 (0, 1]。

    免费景点（price<=0）性价比直接取体验质量（免费且优质 = 最高性价比）；
    用 (1 + price/PRICE_REFERENCE) 做分母，避免除以 0 并把比值压缩到 (0,1]。
    同一质量下票价越高性价比越低，体现「花更少的钱、得到更好的体验」。
    """
    quality = float(r.get("_score") or 0)
    price = _price(r)
    if price <= 0:
        return quality
    return quality / (1.0 + price / PRICE_REFERENCE)


def _init_chromosome(n: int, rng: random.Random) -> list[int]:
    """染色体 = 0..n-1 的一个排列（保证景点不重复）。"""
    chrom = list(range(n))
    rng.shuffle(chrom)
    return chrom


def _fitness(
    chrom: list[int],
    pool: list[dict[str, Any]],
    days: int,
    budget_cap: float | None,
    price_weight: float,
    value_weight: float,
    depth_bonus: float,
    slot_count: int,
) -> float:
    genes = chrom[:slot_count]

    total_score = 0.0
    total_value = 0.0
    distance = 0.0
    total_price = 0.0
    depth = 0.0
    coords: list[tuple[float, float] | None] = []

    for i in genes:
        r = pool[i]
        total_score += float(r.get("_score") or 0)
        # 性价比奖励：经济型重仓高性价比景点，深度游则弱化这一项
        total_value += value_for_money(r)
        total_price += _price(r)
        coords.append(_coord(r))
        # 深度偏好：高质量景点给予额外奖励（强化深度游的体验质量倾向）
        depth += _quality(r)

    # 景点间距离惩罚（相邻时段）
    prev = coords[0] if coords else None
    for c in coords[1:]:
        distance += _distance_km(prev, c)
        prev = c

    # 每日超时惩罚
    overtime = 0.0
    for d in range(days):
        day_genes = genes[d * 3 : (d + 1) * 3]
        day_minutes = sum(_duration(pool[i]) for i in day_genes)
        if day_minutes > DAILY_BUDGET_MINUTES:
            overtime += day_minutes - DAILY_BUDGET_MINUTES

    # 门票成本惩罚：对「总门票价」敏感（经济型严控价格、深度游弱化价格）
    price_cost = PRICE_COEF * price_weight * total_price
    # 额外硬约束：超出预算的部分再加倍惩罚（预算不设限时跳过）
    over_price = max(0.0, total_price - budget_cap) if budget_cap else 0.0
    price_cost += PRICE_COEF * 2.0 * over_price

    return (
        total_score
        + value_weight * total_value
        + depth_bonus * depth
        - DISTANCE_COEF * distance
        - OVERTIME_COEF * overtime
        - price_cost
    )


def _tournament_select(
    population: list[list[int]],
    fitnesses: list[float],
    rng: random.Random,
) -> list[int]:
    """锦标赛选择：随机抽 k 个，返回适应度最高的一个。"""
    idx = rng.sample(range(len(population)), TOURNAMENT_K)
    best = max(idx, key=lambda i: fitnesses[i])
    return population[best][:]


def _ox_crossover(a: list[int], b: list[int], rng: random.Random) -> list[int]:
    """OX 顺序交叉：继承 a 的一个片段，其余按 b 的顺序填入，保持排列性质。"""
    n = len(a)
    i, j = sorted(rng.sample(range(n), 2))
    child = [-1] * n
    child[i:j] = a[i:j]
    used = set(a[i:j])
    pos = j
    for gene in b[j:] + b[:j]:
        if gene not in used:
            child[pos % n] = gene
            pos += 1
    return child


def _swap_mutation(chrom: list[int], rng: random.Random) -> None:
    """交换变异：随机交换两个基因位置（不引入新基因，天然不重复）。"""
    i, j = rng.sample(range(len(chrom)), 2)
    chrom[i], chrom[j] = chrom[j], chrom[i]


def _run_ga(
    pool: list[dict[str, Any]],
    days: int,
    budget_cap: float | None,
    price_weight: float,
    value_weight: float,
    depth_bonus: float,
    slot_count: int,
) -> list[int]:
    n = len(pool)
    rng = random.Random(SEED)

    population = [_init_chromosome(n, rng) for _ in range(POP_SIZE)]

    for _ in range(MAX_GENERATIONS):
        fitnesses = [_fitness(c, pool, days, budget_cap, price_weight, value_weight, depth_bonus, slot_count) for c in population]

        # 精英保留
        ranked = sorted(range(POP_SIZE), key=lambda i: fitnesses[i], reverse=True)
        next_pop = [population[ranked[i]][:] for i in range(ELITE_SIZE)]

        while len(next_pop) < POP_SIZE:
            p1 = _tournament_select(population, fitnesses, rng)
            p2 = _tournament_select(population, fitnesses, rng)
            if rng.random() < CROSSOVER_RATE:
                c1 = _ox_crossover(p1, p2, rng)
                c2 = _ox_crossover(p2, p1, rng)
            else:
                c1, c2 = p1[:], p2[:]
            if rng.random() < MUTATION_RATE:
                _swap_mutation(c1, rng)
            if rng.random() < MUTATION_RATE:
                _swap_mutation(c2, rng)
            next_pop.append(c1)
            if len(next_pop) < POP_SIZE:
                next_pop.append(c2)

        population = next_pop

    fitnesses = [_fitness(c, pool, days, budget_cap, price_weight, value_weight, depth_bonus, slot_count) for c in population]
    best = max(range(POP_SIZE), key=lambda i: fitnesses[i])
    return population[best]


def build_routes(
    pool: list[dict[str, Any]],
    *,
    days: int,
    budget_cap: float | None = None,
) -> list[dict[str, Any]]:
    """对候选池跑三种模式，返回 Top3 线路（每条含 label/title/genes）。

    genes 是 pool 下标序列，长度 = min(days*3, len(pool))；itinerary 按天切分解码，
    不足时段补自由活动。
    """
    if not pool:
        return [
            {"label": m["label"], "title": m["title"], "genes": []}
            for m in MODES
        ]

    slot_count = min(days * 3, len(pool))
    routes: list[dict[str, Any]] = []
    for mode in MODES:
        chrom = _run_ga(
            pool,
            days,
            budget_cap,
            mode["price_weight"],
            mode["value_weight"],
            mode["depth_bonus"],
            slot_count,
        )
        routes.append(
            {
                "label": mode["label"],
                "title": mode["title"],
                "genes": chrom[:slot_count],
            }
        )
    return routes
