from __future__ import annotations

import hashlib
import json
import math
import random
from datetime import date, datetime, time, timedelta
from typing import Any, Tuple


CITY_COORDS: dict[str, tuple[float, float]] = {
    "北京": (39.9042, 116.4074),
    "上海": (31.2304, 121.4737),
    "广州": (23.1291, 113.2644),
    "深圳": (22.5431, 114.0579),
    "成都": (30.5728, 104.0668),
    "重庆": (29.5630, 106.5516),
    "西安": (34.3416, 108.9398),
    "杭州": (30.2741, 120.1551),
    "南京": (32.0603, 118.7969),
    "武汉": (30.5928, 114.3055),
    "长沙": (28.2282, 112.9388),
    "郑州": (34.7466, 113.6254),
    "青岛": (36.0671, 120.3826),
    "厦门": (24.4798, 118.0894),
    "昆明": (24.8801, 102.8329),
    "大连": (38.9140, 121.6147),
    "哈尔滨": (45.8038, 126.5349),
    "三亚": (18.2528, 109.5121),
    "乌鲁木齐": (43.8256, 87.6168),
    "拉萨": (29.6520, 91.1721),
}

CITY_TIER: dict[str, int] = {
    "北京": 1,
    "上海": 1,
    "广州": 1,
    "深圳": 1,
    "杭州": 2,
    "南京": 2,
    "成都": 2,
    "重庆": 2,
    "武汉": 2,
    "西安": 2,
    "长沙": 3,
    "郑州": 3,
    "青岛": 3,
    "厦门": 3,
    "昆明": 3,
    "大连": 3,
    "哈尔滨": 3,
    "三亚": 2,
    "乌鲁木齐": 3,
    "拉萨": 4,
}


def build_plan(payload: dict[str, Any]) -> Tuple[dict[str, Any], list[dict[str, str]]]:
    errors: list[dict[str, str]] = []
    warnings: list[str] = []

    origin = _clean_text(payload.get("origin"))
    destination = _clean_text(payload.get("destination"))
    if not origin:
        errors.append({"field": "origin", "message": "出发地不能为空"})
    if not destination:
        errors.append({"field": "destination", "message": "目的地不能为空"})
    if origin and destination and origin == destination:
        errors.append({"field": "destination", "message": "目的地不能与出发地相同"})

    depart_date = _parse_date(payload.get("depart_date"))
    if not depart_date:
        errors.append({"field": "depart_date", "message": "出发日期格式应为 YYYY-MM-DD"})

    stay_nights = _parse_int(payload.get("stay_nights"), default=2)
    if stay_nights is None or stay_nights < 1 or stay_nights > 30:
        errors.append({"field": "stay_nights", "message": "住宿晚数应为 1-30 的整数"})

    travelers = _parse_int(payload.get("travelers"), default=1)
    if travelers is None or travelers < 1 or travelers > 9:
        errors.append({"field": "travelers", "message": "人数应为 1-9 的整数"})

    budget_cap = _parse_float(payload.get("budget_cap"))
    if budget_cap is not None and (budget_cap <= 0 or budget_cap > 1_000_000):
        errors.append({"field": "budget_cap", "message": "预算上限不合法"})

    transport_modes = payload.get("transport_modes")
    if not isinstance(transport_modes, list):
        transport_modes = []
    transport_modes = [str(m).strip().lower() for m in transport_modes if str(m).strip()]
    transport_modes = [m for m in transport_modes if m in {"train", "flight"}]
    if not transport_modes:
        transport_modes = ["train", "flight"]

    interests = payload.get("interests")
    if not isinstance(interests, list):
        interests = []
    interests = [str(i).strip() for i in interests if str(i).strip()]

    trip_type = str(payload.get("trip_type") or "one_way").strip().lower()
    if trip_type not in {"one_way", "round_trip"}:
        trip_type = "one_way"

    lodging_pref = payload.get("lodging_pref") if isinstance(payload.get("lodging_pref"), dict) else {}
    max_price_per_night = _parse_float(lodging_pref.get("max_price_per_night"))
    if max_price_per_night is not None and (max_price_per_night < 50 or max_price_per_night > 50_000):
        errors.append(
            {
                "field": "lodging_pref.max_price_per_night",
                "message": "每晚价格上限不合法",
            }
        )

    max_distance_km = _parse_float(lodging_pref.get("distance_km"))
    if max_distance_km is not None and (max_distance_km <= 0 or max_distance_km > 100):
        errors.append({"field": "lodging_pref.distance_km", "message": "距离范围不合法"})

    if errors:
        return {}, errors

    normalized_request = {
        "origin": origin,
        "destination": destination,
        "depart_date": depart_date.isoformat(),
        "stay_nights": stay_nights,
        "travelers": travelers,
        "budget_cap": float(budget_cap) if budget_cap is not None else None,
        "transport_modes": transport_modes,
        "interests": interests,
        "trip_type": trip_type,
        "lodging_pref": {
            "max_price_per_night": float(max_price_per_night) if max_price_per_night is not None else None,
            "distance_km": float(max_distance_km) if max_distance_km is not None else None,
        },
    }

    seed = _stable_seed(normalized_request)
    rng = random.Random(seed)

    distance_km = _estimate_distance_km(origin, destination, warnings)
    return_date = depart_date + timedelta(days=stay_nights) if trip_type == "round_trip" else None
    transport_offers = _generate_transport_offers(
        origin=origin,
        destination=destination,
        depart_date=depart_date,
        distance_km=distance_km,
        modes=transport_modes,
        travelers=travelers,
        rng=rng,
        round_trip=(trip_type == "round_trip"),
        return_date=return_date,
    )
    lodging_offers = _generate_lodging_offers(
        destination=destination,
        stay_nights=stay_nights,
        travelers=travelers,
        max_price_per_night=max_price_per_night,
        max_distance_km=max_distance_km,
        rng=rng,
    )

    if not transport_offers:
        warnings.append("未找到可用的交通候选，已为你推荐可用方案")
        transport_offers = _generate_transport_offers(
            origin=origin,
            destination=destination,
            depart_date=depart_date,
            distance_km=distance_km,
            modes=["train", "flight"],
            travelers=travelers,
            rng=rng,
            round_trip=(trip_type == "round_trip"),
            return_date=return_date,
        )

    if not lodging_offers:
        warnings.append("未找到符合条件的住宿候选，已为你放宽筛选条件")
        lodging_offers = _generate_lodging_offers(
            destination=destination,
            stay_nights=stay_nights,
            travelers=travelers,
            max_price_per_night=None,
            max_distance_km=None,
            rng=rng,
        )

    combos = _combine_offers(
        transport_offers=transport_offers,
        lodging_offers=lodging_offers,
        stay_nights=stay_nights,
        travelers=travelers,
        budget_cap=budget_cap,
    )
    if not combos:
        warnings.append("预算/筛选条件过严，已忽略预算上限给出最低价方案")
        combos = _combine_offers(
            transport_offers=transport_offers,
            lodging_offers=lodging_offers,
            stay_nights=stay_nights,
            travelers=travelers,
            budget_cap=None,
        )

    combos.sort(key=lambda c: (c["total_price"], c["metrics"]["duration_hours"]))

    cheapest = combos[0]
    used: set = {_combo_key(cheapest)}
    fast = _pick_fast(combos, cheapest_total=cheapest["total_price"], exclude=used)
    used.add(_combo_key(fast))
    comfy = _pick_comfy(combos, cheapest_total=cheapest["total_price"], exclude=used)
    used.add(_combo_key(comfy))
    smart = _pick_smart(combos, cheapest_total=cheapest["total_price"], exclude=used)

    median_transport_pp = _median([t["price_per_person"] for t in transport_offers])
    median_lodging_pn = _median([h["price_per_night"] for h in lodging_offers])

    def _opts(label: str, title: str, combo: dict[str, Any]) -> dict[str, Any]:
        return _build_option(
            label=label,
            title=title,
            combo=combo,
            origin=origin,
            destination=destination,
            travelers=travelers,
            median_transport_pp=median_transport_pp,
            median_lodging_pn=median_lodging_pn,
            budget_cap=budget_cap,
            trip_type=trip_type,
        )

    options = [
        _opts("cheap", "最省钱", cheapest),
        _opts("fast", "更省时", fast),
        _opts("comfy", "更舒适", comfy),
        _opts("smart", "智能推荐", smart),
    ]

    plan = {
        "summary": {
            "route": f"{origin} → {destination}",
            "origin": origin,
            "destination": destination,
            "depart_date": depart_date.isoformat(),
            "nights": stay_nights,
            "travelers": travelers,
            "budget_cap": float(budget_cap) if budget_cap is not None else None,
            "trip_type": trip_type,
            "interests": interests,
        },
        "request": normalized_request,
        "options": options,
        "warnings": warnings,
    }
    return plan, []


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _parse_int(value: Any, *, default: int | None = None) -> int | None:
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _parse_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_date(value: Any) -> date | None:
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return None


def _stable_seed(obj: dict[str, Any]) -> int:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return int(hashlib.sha256(raw).hexdigest()[:12], 16)


def _haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = a
    lat2, lon2 = b
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def _estimate_distance_km(origin: str, destination: str, warnings: list[str]) -> float:
    a = CITY_COORDS.get(origin)
    b = CITY_COORDS.get(destination)
    if a and b:
        return _haversine_km(a, b)
    warnings.append("部分城市不在坐标库中，已使用默认距离进行计算")
    return 800.0


def _generate_transport_offers(
    *,
    origin: str,
    destination: str,
    depart_date: date,
    distance_km: float,
    modes: list[str],
    travelers: int,
    rng: random.Random,
    round_trip: bool = False,
    return_date: date | None = None,
) -> list[dict[str, Any]]:
    offers: list[dict[str, Any]] = []

    def mk_times(base: list[str]) -> list[time]:
        out: list[time] = []
        for t in base:
            hh, mm = t.split(":")
            out.append(time(int(hh), int(mm)))
        return out

    if "train" in modes:
        times = mk_times(["06:50", "08:20", "10:10", "13:40", "17:30", "19:55"])
        base_speed = 260.0 if distance_km <= 1200 else 230.0
        base_price = 28 + distance_km * 0.34
        for i, depart_t in enumerate(times):
            peak_factor = 1.08 if depart_t.hour in {8, 10, 17} else 0.98
            comfort_factor = 1.02 if i % 3 == 0 else 0.95
            price_pp = _cny_round(base_price * peak_factor * comfort_factor, step=10)
            duration_hours = max(1.0, distance_km / base_speed + 0.6)
            transfers = 0 if distance_km <= 900 else (1 if rng.random() < 0.35 else 0)
            return_leg = _build_return_leg(
                mode="train",
                origin=origin,
                destination=destination,
                return_date=return_date,
                distance_km=distance_km,
                duration_hours=duration_hours,
            ) if round_trip else None
            offer = _build_transport_offer(
                mode="train",
                title="高铁/动车",
                origin=origin,
                destination=destination,
                depart_date=depart_date,
                depart_time=depart_t,
                duration_hours=duration_hours,
                transfers=transfers,
                price_per_person=price_pp,
                return_leg=return_leg,
            )
            offers.append(offer)

    if "flight" in modes:
        times = mk_times(["07:30", "12:20", "16:45", "20:10", "23:15"])
        base_price = 260 + distance_km * 0.55
        for depart_t in times:
            red_eye = depart_t.hour >= 22 or depart_t.hour <= 6
            time_factor = 0.86 if red_eye else (1.05 if depart_t.hour in {12, 16, 20} else 0.98)
            promo_factor = rng.uniform(0.92, 1.08)
            price_pp = _cny_round(base_price * time_factor * promo_factor, step=10)
            duration_hours = max(1.0, distance_km / 750.0 + 1.7)
            return_leg = _build_return_leg(
                mode="flight",
                origin=origin,
                destination=destination,
                return_date=return_date,
                distance_km=distance_km,
                duration_hours=duration_hours,
            ) if round_trip else None
            offer = _build_transport_offer(
                mode="flight",
                title="国内航班",
                origin=origin,
                destination=destination,
                depart_date=depart_date,
                depart_time=depart_t,
                duration_hours=duration_hours,
                transfers=0,
                price_per_person=price_pp,
                return_leg=return_leg,
            )
            offer["flags"]["red_eye"] = bool(red_eye)
            offers.append(offer)

    offers.sort(key=lambda o: (o["price_per_person"], o["duration_hours"]))
    return offers[:18]


def _build_leg(
    *,
    mode: str,
    title: str,
    origin: str,
    destination: str,
    depart_date: date,
    depart_time: time,
    duration_hours: float,
    transfers: int,
    price_per_person: int,
) -> dict[str, Any]:
    depart_dt = datetime.combine(depart_date, depart_time)
    arrive_dt = depart_dt + timedelta(hours=duration_hours)
    arrive_suffix = "+1" if arrive_dt.date() != depart_date else ""

    if mode == "train":
        deeplink = "https://www.12306.cn/index/"
        link_label = "打开 12306"
    else:
        deeplink = f"https://www.baidu.com/s?wd={origin}{destination}机票"
        link_label = "搜索机票"

    return {
        "mode": mode,
        "title": title,
        "provider": "mock",
        "price_per_person": price_per_person,
        "duration_hours": round(duration_hours, 2),
        "transfers": int(transfers),
        "depart_date": depart_date.isoformat(),
        "depart_time": depart_dt.strftime("%H:%M"),
        "arrive_time": arrive_dt.strftime("%H:%M") + arrive_suffix,
        "booking_links": [{"label": link_label, "url": deeplink}],
        "flags": {"red_eye": False},
    }


def _build_return_leg(
    *,
    mode: str,
    origin: str,
    destination: str,
    return_date: date | None,
    distance_km: float,
    duration_hours: float,
) -> dict[str, Any] | None:
    if return_date is None:
        return None
    if mode == "train":
        depart_t = time(16, 20)
        price_pp = _cny_round((28 + distance_km * 0.34) * 0.96, step=10)
        title = "高铁/动车"
    else:
        depart_t = time(17, 45)
        price_pp = _cny_round((260 + distance_km * 0.55) * 0.95, step=10)
        title = "国内航班"
    # 返程方向与去程相反
    return _build_leg(
        mode=mode,
        title=title,
        origin=destination,
        destination=origin,
        depart_date=return_date,
        depart_time=depart_t,
        duration_hours=duration_hours,
        transfers=0,
        price_per_person=price_pp,
    )


def _build_transport_offer(
    *,
    mode: str,
    title: str,
    origin: str,
    destination: str,
    depart_date: date,
    depart_time: time,
    duration_hours: float,
    transfers: int,
    price_per_person: int,
    return_leg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    leg = _build_leg(
        mode=mode,
        title=title,
        origin=origin,
        destination=destination,
        depart_date=depart_date,
        depart_time=depart_time,
        duration_hours=duration_hours,
        transfers=transfers,
        price_per_person=price_per_person,
    )
    if return_leg:
        leg["outbound_price_per_person"] = int(price_per_person)
        leg["price_per_person"] = int(price_per_person) + int(return_leg["price_per_person"])
        leg["return_leg"] = return_leg
    return leg


def _generate_lodging_offers(
    *,
    destination: str,
    stay_nights: int,
    travelers: int,
    max_price_per_night: float | None,
    max_distance_km: float | None,
    rng: random.Random,
) -> list[dict[str, Any]]:
    tier = CITY_TIER.get(destination, 3)
    base = {1: 420, 2: 330, 3: 260, 4: 210}.get(tier, 260)

    rooms = math.ceil(travelers / 2)
    hotels: list[dict[str, Any]] = []

    name_tokens = ["云栖", "远山", "清风", "栖岸", "星河", "漫旅", "拾光", "澄空", "行止", "沐野"]
    for i in range(14):
        distance_km = round(rng.uniform(0.8, 9.5), 1)
        rating = round(rng.uniform(3.9, 4.8), 1)
        breakfast = rng.random() < 0.45

        price_factor = rng.uniform(0.75, 1.28)
        if distance_km <= 2.0:
            price_factor *= 1.12
        if breakfast:
            price_factor *= 1.06

        price_per_night = _cny_round(base * price_factor, step=10)

        if max_price_per_night is not None and price_per_night > max_price_per_night:
            continue
        if max_distance_km is not None and distance_km > max_distance_km:
            continue

        name = f"{destination}·{name_tokens[i % len(name_tokens)]}酒店"
        hotels.append(
            {
                "name": name,
                "provider": "mock",
                "price_per_night": price_per_night,
                "distance_km": distance_km,
                "rating": rating,
                "breakfast": breakfast,
                "rooms": rooms,
                "booking_links": [
                    {
                        "label": "搜索酒店",
                        "url": f"https://www.baidu.com/s?wd={destination}酒店",
                    }
                ],
            }
        )

    hotels.sort(key=lambda h: (h["price_per_night"], h["distance_km"], -h["rating"]))
    return hotels[:18]


def _combine_offers(
    *,
    transport_offers: list[dict[str, Any]],
    lodging_offers: list[dict[str, Any]],
    stay_nights: int,
    travelers: int,
    budget_cap: float | None,
) -> list[dict[str, Any]]:
    combos: list[dict[str, Any]] = []
    for t in transport_offers:
        for h in lodging_offers:
            transport_total = int(t["price_per_person"] * travelers)
            lodging_total = int(h["price_per_night"] * stay_nights * h["rooms"])
            total = transport_total + lodging_total
            if budget_cap is not None and total > budget_cap:
                continue
            combos.append(
                {
                    "total_price": int(total),
                    "breakdown": {"transport": transport_total, "lodging": lodging_total},
                    "transport": t,
                    "lodging": h,
                    "metrics": {
                        "duration_hours": float(t["duration_hours"]),
                        "transfers": int(t["transfers"]),
                        "depart_time": t["depart_time"],
                        "arrive_time": t["arrive_time"],
                        "rooms": int(h["rooms"]),
                        "nights": int(stay_nights),
                    },
                }
            )
    return combos


def _combo_key(combo: dict[str, Any]) -> tuple:
    """唯一标识一个「交通 + 住宿」组合，用于在四个方案间去重。"""
    t = combo["transport"]
    h = combo["lodging"]
    return (t.get("mode"), t.get("depart_time"), h.get("name") or h.get("price_per_night"))


def _pick_fast(combos: list[dict[str, Any]], *, cheapest_total: int, exclude: set = frozenset()) -> dict[str, Any]:
    """更省时：优先耗时最短（通常为航班），溢价上限放宽到最省钱的 2.5 倍。"""
    candidates = [c for c in combos if c["total_price"] <= cheapest_total * 2.5 and _combo_key(c) not in exclude]
    if not candidates:
        candidates = [c for c in combos if _combo_key(c) not in exclude]
    if not candidates:
        candidates = combos[:]
    return min(
        candidates,
        key=lambda c: (c["metrics"]["duration_hours"], c["transport"]["depart_time"], c["total_price"]),
    )


def _pick_comfy(combos: list[dict[str, Any]], *, cheapest_total: int, exclude: set = frozenset()) -> dict[str, Any]:
    """更舒适：优先航班（少换乘/非红眼）+ 高评分近市中心酒店，溢价上限放宽到 3 倍。"""
    candidates = [c for c in combos if c["total_price"] <= cheapest_total * 3.0 and _combo_key(c) not in exclude]
    if not candidates:
        candidates = [c for c in combos if _combo_key(c) not in exclude]
    if not candidates:
        candidates = combos[:]

    def key(c: dict[str, Any]):
        t = c["transport"]
        h = c["lodging"]
        mode_penalty = 0 if t.get("mode") == "flight" else 1
        red_eye = 1 if t.get("flags", {}).get("red_eye") else 0
        return (
            mode_penalty,
            int(t.get("transfers", 0)),
            red_eye,
            float(h.get("distance_km", 0)),
            -float(h.get("rating", 0)),
            c["total_price"],
        )

    return min(candidates, key=key)


def _pick_smart(combos: list[dict[str, Any]], *, cheapest_total: int, exclude: set = frozenset()) -> dict[str, Any]:
    """智能推荐：从「非红眼航班」里挑性价比最高（价格 / 耗时 / 舒适均衡）的组合。

    与其它三者的区分：
    - 最省钱：高铁 + 最便宜酒店；
    - 更省时：最早/最快航班（可能是红眼）+ 最便宜酒店；
    - 更舒适：航班 + 评分高、距市中心近的贵酒店；
    - 智能推荐：不熬夜的航班 + 价格适中、性价比高的酒店。
    """
    candidates = [c for c in combos if c["total_price"] <= cheapest_total * 2.5 and _combo_key(c) not in exclude]
    if not candidates:
        candidates = [c for c in combos if _combo_key(c) not in exclude]
    if not candidates:
        candidates = combos[:]

    pool = [
        c
        for c in candidates
        if c["transport"].get("mode") == "flight"
        and not c["transport"].get("flags", {}).get("red_eye")
    ]
    if not pool:
        pool = candidates

    prices = [c["total_price"] for c in pool]
    durs = [c["metrics"]["duration_hours"] for c in pool]
    min_price, max_price = min(prices), max(prices)
    min_dur, max_dur = min(durs), max(durs)
    price_span = max(1, max_price - min_price)
    dur_span = max(1e-6, max_dur - min_dur)

    def key(c: dict[str, Any]) -> float:
        price_score = 1 - (c["total_price"] - min_price) / price_span
        dur_score = 1 - (c["metrics"]["duration_hours"] - min_dur) / dur_span
        h = c["lodging"]
        comfort_score = 1 - (
            0.4 * min(1.0, float(h.get("distance_km", 0)) / 10.0)
            + 0.6 * (1 - min(1.0, float(h.get("rating", 0)) / 5.0))
        )
        # 价格 0.45 / 耗时 0.25 / 舒适 0.30，返回负值以便 min 取最大综合分
        return -(0.45 * price_score + 0.25 * dur_score + 0.30 * comfort_score)

    return min(pool, key=key)


def _build_option(
    *,
    label: str,
    title: str,
    combo: dict[str, Any],
    origin: str,
    destination: str,
    travelers: int,
    median_transport_pp: float,
    median_lodging_pn: float,
    budget_cap: float | None,
    trip_type: str = "one_way",
) -> dict[str, Any]:
    transport = combo["transport"]
    lodging = combo["lodging"]
    breakdown = combo["breakdown"]

    explanation: list[str] = []
    if label == "smart":
        explanation.append("智能推荐：综合价格、耗时与舒适度做多目标权衡，兼顾性价比与体验。")

    mode_label = "高铁" if transport["mode"] == "train" else "航班"
    return_leg = transport.get("return_leg")
    if return_leg:
        explanation.append(
            f"交通（往返）：去程 {mode_label} {transport['depart_time']} → {transport['arrive_time']}；"
            f"返程 {return_leg['depart_time']} → {return_leg['arrive_time']}（{return_leg['depart_date']}），换乘 {transport['transfers']} 次"
        )
    else:
        explanation.append(
            f"交通：{mode_label} {transport['depart_time']} → {transport['arrive_time']}，换乘 {transport['transfers']} 次"
        )
    explanation.append(
        f"住宿：{lodging['name']}，{combo['metrics']['nights']} 晚 × {combo['metrics']['rooms']} 间，每晚 ¥{lodging['price_per_night']}（距中心约 {lodging['distance_km']}km，评分 {lodging['rating']}）"
    )

    diff_transport = median_transport_pp - float(transport["price_per_person"])
    if abs(diff_transport) >= 30:
        if diff_transport > 0:
            explanation.append(f"交通比同批候选便宜约 ¥{_cny_round(diff_transport, step=10)}/人")
        else:
            explanation.append(f"交通更快/更合适，但价格约高 ¥{_cny_round(-diff_transport, step=10)}/人")

    diff_hotel = median_lodging_pn - float(lodging["price_per_night"])
    if abs(diff_hotel) >= 30:
        if diff_hotel > 0:
            explanation.append(f"住宿比同批候选便宜约 ¥{_cny_round(diff_hotel, step=10)}/晚/间")
        else:
            explanation.append(f"住宿评分/位置更好，但每晚约多 ¥{_cny_round(-diff_hotel, step=10)}/间")

    if budget_cap is not None:
        if combo["total_price"] <= budget_cap:
            explanation.append("总价满足你的预算上限")
        else:
            explanation.append("总价超过你的预算上限，建议调整预算或筛选条件")

    booking_links = []
    booking_links.extend(transport.get("booking_links", []))
    if return_leg:
        booking_links.extend(return_leg.get("booking_links", []))
    booking_links.extend(lodging.get("booking_links", []))

    return {
        "label": label,
        "title": title,
        "total_price": combo["total_price"],
        "price_per_person": _cny_round(combo["total_price"] / max(1, travelers), step=1),
        "currency": "CNY",
        "breakdown": breakdown,
        "transport": transport,
        "lodging": lodging,
        "metrics": combo["metrics"],
        "booking_links": booking_links,
        "explanation": explanation[:6],
    }


def _median(values: list[float]) -> float:
    if not values:
        return 0.0
    xs = sorted(values)
    mid = len(xs) // 2
    if len(xs) % 2 == 1:
        return float(xs[mid])
    return (float(xs[mid - 1]) + float(xs[mid])) / 2


def _cny_round(value: float, *, step: int = 10) -> int:
    if step <= 1:
        return int(round(value))
    return int(round(value / step) * step)
