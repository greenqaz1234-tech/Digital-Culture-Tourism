"""行程规划：基于改进遗传算法与多目标评分生成每日活动安排。

核心思想
--------
1. 对候选文旅资源池用熵权法（:func:`entropy.entropy_weights`）客观赋权，
   与 :func:`optimizer.score_resource` 的多目标评分融合（0.6 / 0.4）。
2. 用 :func:`genetic.build_routes` 跑改进遗传算法（锦标赛选择 + OX 交叉 +
   交换变异 + 精英保留），输出整条线路 Top3（经济型 / 均衡型 / 深度游）。
3. 将每条线路按天切分，再把当天活动按时段（上午 / 下午 / 晚上）排布，
   非遗/夜游类资源优先安排在晚间，最终生成可执行的每日行程。
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from genetic import build_routes, value_for_money
from optimizer import cultural_match, has_night_tag, score_resource
from entropy import entropy_weights

_SLOTS = ["上午", "下午", "晚上"]


def build_itinerary(
    *,
    plan: dict[str, Any],
    option_label: str,
    resources: list[dict[str, Any]],
) -> dict[str, Any]:
    summary = plan.get("summary") or {}
    destination = str(summary.get("destination") or "").strip()
    interests = summary.get("interests") or []
    trip_type = summary.get("trip_type") or "one_way"

    depart_date = _parse_date(str(summary.get("depart_date") or ""))

    nights = int(summary.get("nights") or 1)
    days = max(1, nights + 1)

    options = plan.get("options") or []
    selected = next((o for o in options if o.get("label") == option_label), None) or next(
        (o for o in options if o.get("label") == "cheap"), None
    )
    if not selected and options:
        selected = options[0]
    if not selected:
        selected = {"label": option_label, "title": "方案", "breakdown": {}, "transport": {}, "lodging": {}}

    # 去重构建候选池
    pool: list[dict[str, Any]] = []
    seen: set[str] = set()
    for r in resources:
        rid = r.get("resource_id")
        if not rid or rid in seen:
            continue
        seen.add(rid)
        pool.append(dict(r))

    # 核心技术：熵权法对候选池客观赋权，融合“多目标评分 + 客观权重”
    entropy = entropy_weights(pool, destination, interests)
    weight_by_id = entropy["weights"]
    for r in pool:
        base_score = score_resource(r, interests, destination)
        r["_weight"] = weight_by_id.get(str(r.get("resource_id")), 0.0)
        r["_score"] = round(0.6 * base_score + 0.4 * r["_weight"], 4)
        r["_value_for_money"] = round(value_for_money(r), 4)

    pool.sort(key=lambda r: -float(r["_score"]))

    # 核心技术：改进遗传算法生成整条线路 Top3（经济/均衡/深度游）；
    # 熵权法的客观权重已融合进 pool 里每个资源的 _score。
    budget_cap = summary.get("budget_cap")
    routes_genes = build_routes(pool, days=days, budget_cap=budget_cap)

    routes = [
        {
            "label": rg["label"],
            "title": rg["title"],
            "days": _decode_route(rg["genes"], pool, days, depart_date, interests, destination),
        }
        for rg in routes_genes
    ]

    itinerary = {
        "summary": {
            "route": summary.get("route"),
            "origin": summary.get("origin"),
            "destination": destination,
            "depart_date": summary.get("depart_date"),
            "nights": summary.get("nights"),
            "travelers": summary.get("travelers"),
            "budget_cap": summary.get("budget_cap"),
            "trip_type": trip_type,
            "interests": interests,
        },
        "selected": {
            "label": selected.get("label"),
            "title": selected.get("title"),
            "total_price": selected.get("total_price"),
            "price_per_person": selected.get("price_per_person"),
            "currency": selected.get("currency"),
            "breakdown": selected.get("breakdown"),
            "transport": selected.get("transport"),
            "lodging": selected.get("lodging"),
            "booking_links": selected.get("booking_links") or [],
        },
        "routes": routes,
    }
    return itinerary


def _parse_date(value: str):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _decode_route(
    genes: list[int],
    pool: list[dict[str, Any]],
    days: int,
    depart_date: Any,
    interests: list[str],
    destination: str,
) -> list[dict[str, Any]]:
    """把遗传算法的基因序列（pool 下标）解码为每日三时段行程。"""
    day_plans: list[dict[str, Any]] = []
    for d in range(days):
        date_obj = depart_date + timedelta(days=d) if depart_date else None
        chosen = [pool[i] for i in genes[d * 3 : d * 3 + 3]]
        items = _build_day_items(chosen, interests, destination)
        day_plans.append(
            {
                "day": d + 1,
                "date": date_obj.isoformat() if date_obj else "",
                "title": f"第{d+1}天",
                "items": items,
            }
        )
    return day_plans


def _build_day_items(
    chosen: list[dict[str, Any]],
    interests: list[str],
    destination: str,
) -> list[dict[str, Any]]:
    """把遗传算法选出的活动排到上午 / 下午 / 晚上三个时段，不足处补自由活动提示。"""
    daytime = sorted(
        [r for r in chosen if not has_night_tag(r.get("tags"))],
        key=lambda r: (-int(r.get("duration_minutes") or 60), -float(r.get("_score") or 0)),
    )
    night = sorted(
        [r for r in chosen if has_night_tag(r.get("tags"))],
        key=lambda r: -float(r.get("_score") or 0),
    )

    ordered: list[dict[str, Any]] = []
    used: set[str] = set()

    def take(lst: list[dict[str, Any]]) -> dict[str, Any] | None:
        for r in lst:
            rid = r.get("resource_id")
            if rid not in used:
                used.add(rid)
                return r
        return None

    # 上午、下午优先安排日间活动，晚上优先安排夜游/美食类活动
    r = take(daytime) or take(night)
    if r:
        ordered.append(r)
    r = take(daytime) or take(night)
    if r:
        ordered.append(r)
    r = take(night) or take(daytime)
    if r:
        ordered.append(r)

    items: list[dict[str, Any]] = []
    for slot, r in zip(_SLOTS, ordered):
        items.append(_resource_item(slot, r, destination, interests))

    # 剩余时段补自由活动/美食提示
    fallback = {
        "上午": ("自由活动", "按你的节奏安排，也可以替换为其他资源。"),
        "下午": ("自由活动", "可前往周边街区或体验一家本地小店。"),
        "晚上": ("美食 / 夜景", "优先选择交通方便、评价更高的区域，或体验非遗夜演。"),
    }
    for slot in _SLOTS:
        if not any(it.get("slot") == slot for it in items):
            title, summary = fallback[slot]
            items.append({"slot": slot, "kind": "note", "title": title, "summary": summary})

    # 保持 上午 / 下午 / 晚上 顺序
    items.sort(key=lambda it: _SLOTS.index(it.get("slot", "上午")))
    return items


def _resource_item(
    slot: str,
    r: dict[str, Any],
    destination: str,
    interests: list[str],
) -> dict[str, Any]:
    tags = r.get("tags") or []
    return {
        "slot": slot,
        "kind": "resource",
        "cultural_match": cultural_match(tags, interests, destination),
        "weight": float(r.get("_weight") or 0),
        "score": float(r.get("_score") or 0),
        "value_for_money": float(r.get("_value_for_money") or value_for_money(r)),
        "resource": {
            "resource_id": r.get("resource_id"),
            "city": r.get("city") or destination,
            "title": r.get("title"),
            "category": r.get("category"),
            "summary": r.get("summary"),
            "cover_url": r.get("cover_url"),
            "price_from": r.get("price_from"),
            "duration_minutes": r.get("duration_minutes"),
            "rating": r.get("rating"),
            "tags": tags,
            "heat": r.get("heat"),
            "booking_url": r.get("booking_url"),
            "address": r.get("address"),
            "lng": r.get("lng"),
            "lat": r.get("lat"),
            "tel": r.get("tel"),
        },
    }
