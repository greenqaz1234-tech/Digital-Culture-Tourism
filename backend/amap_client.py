"""高德 Web 服务 API 客户端（运行时实时调用）。

仅由后端 /api/amap/* 代理路由调用，Key 不暴露给前端。
无 Key、超时、或高德返回非 status=1 时抛出 AmapError，由路由层转成 JSON 错误。
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Any, Optional

from amap_config import AMAP_KEY, PLACE_TEXT_URL

PLACE_AROUND_URL = "https://restapi.amap.com/v3/place/around"
PLACE_DETAIL_URL = "https://restapi.amap.com/v3/place/detail"
GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
DIRECTION_DRIVING_URL = "https://restapi.amap.com/v3/direction/driving"
DIRECTION_TRANSIT_URL = "https://restapi.amap.com/v3/direction/transit/integrated"
DIRECTION_WALKING_URL = "https://restapi.amap.com/v3/direction/walking"


class AmapError(RuntimeError):
    """高德接口错误（无 Key、调用失败、返回非 1）。"""


def _get_json(url: str) -> dict[str, Any]:
    if not AMAP_KEY:
        raise AmapError("未配置 AMAP_KEY")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except AmapError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise AmapError(f"高德接口调用失败: {exc}") from exc
    if str(data.get("status")) != "1":
        raise AmapError(str(data.get("info") or "高德接口返回错误"))
    return data


def _poi_list(data: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for p in data.get("pois") or []:
        loc = (p.get("location") or "").split(",")
        out.append(
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "address": p.get("address"),
                "location": p.get("location"),
                "lng": loc[0] if len(loc) == 2 else "",
                "lat": loc[1] if len(loc) == 2 else "",
                "tel": p.get("tel"),
                "type": p.get("type"),
                "adname": p.get("adname"),
                "distance": p.get("distance"),
            }
        )
    return out


def search_poi(
    keywords: str,
    city: Optional[str] = None,
    offset: int = 20,
    page: int = 1,
) -> dict[str, Any]:
    params: dict[str, str] = {
        "keywords": keywords,
        "key": AMAP_KEY,
        "offset": str(offset),
        "page": str(page),
        "extensions": "base",
    }
    if city:
        params["city"] = city
    data = _get_json(PLACE_TEXT_URL + "?" + urllib.parse.urlencode(params))
    return {"count": int(data.get("count") or 0), "pois": _poi_list(data)}


def search_around(
    location: str,
    keywords: Optional[str] = None,
    radius: int = 3000,
    offset: int = 20,
    page: int = 1,
) -> dict[str, Any]:
    params: dict[str, str] = {
        "location": location,
        "key": AMAP_KEY,
        "radius": str(radius),
        "offset": str(offset),
        "page": str(page),
        "extensions": "base",
    }
    if keywords:
        params["keywords"] = keywords
    data = _get_json(PLACE_AROUND_URL + "?" + urllib.parse.urlencode(params))
    return {"count": int(data.get("count") or 0), "pois": _poi_list(data)}


def geocode(address: str, city: Optional[str] = None) -> dict[str, Any]:
    params: dict[str, str] = {"address": address, "key": AMAP_KEY}
    if city:
        params["city"] = city
    data = _get_json(GEOCODE_URL + "?" + urllib.parse.urlencode(params))
    geos = data.get("geocodes") or []
    if not geos:
        raise AmapError("未找到该地址对应的坐标")
    g = geos[0]
    loc = (g.get("location") or "").split(",")
    return {
        "location": g.get("location"),
        "lng": loc[0] if len(loc) == 2 else "",
        "lat": loc[1] if len(loc) == 2 else "",
        "formatted_address": g.get("formatted_address"),
    }


def _to_lnglat(text: str) -> str:
    """把「lng,lat」或地名统一转成「lng,lat」。"""
    raw = (text or "").strip()
    if "," in raw:
        parts = raw.split(",")
        if len(parts) == 2:
            try:
                return f"{float(parts[0]):.6f},{float(parts[1]):.6f}"
            except ValueError:
                pass
    g = geocode(raw)
    return g["location"]


def route(
    origin: str,
    destination: str,
    mode: str = "driving",
    city: Optional[str] = None,
) -> dict[str, Any]:
    if mode not in ("driving", "transit", "walking"):
        raise AmapError("不支持的出行方式")
    origin_loc = _to_lnglat(origin)
    dest_loc = _to_lnglat(destination)

    params: dict[str, str] = {
        "key": AMAP_KEY,
        "origin": origin_loc,
        "destination": dest_loc,
        "extensions": "base",
    }
    if mode == "driving":
        url_base = DIRECTION_DRIVING_URL
    elif mode == "transit":
        url_base = DIRECTION_TRANSIT_URL
        if city:
            params["city"] = city
    else:
        url_base = DIRECTION_WALKING_URL

    data = _get_json(url_base + "?" + urllib.parse.urlencode(params))

    if mode == "transit":
        transits = (data.get("route") or {}).get("transits") or []
        if not transits:
            raise AmapError("未找到公交路线")
        t = transits[0]
        return {
            "mode": mode,
            "distance_m": int(t.get("distance") or 0),
            "duration_s": int(t.get("duration") or 0),
            "cost": float(t.get("cost") or 0),
            "origin": origin_loc,
            "destination": dest_loc,
        }

    route_obj = data.get("route") or {}
    paths = route_obj.get("paths") or []
    if not paths:
        raise AmapError("未找到路线")
    p = paths[0]
    return {
        "mode": mode,
        "distance_m": int(p.get("distance") or 0),
        "duration_s": int(p.get("duration") or 0),
        "taxi_cost": (float(route_obj.get("taxi_cost") or 0) if route_obj.get("taxi_cost") else None),
        "origin": origin_loc,
        "destination": dest_loc,
    }


def search_attractions(city: str, offset: int = 30, page: int = 1) -> dict[str, Any]:
    """实时搜索某城市的文旅景点（风景名胜/博物馆/公园等）。"""
    return search_poi("风景名胜", city=city, offset=offset, page=page)


def _infer_category_tags(type_str: str) -> tuple[str, list[str]]:
    """根据高德 POI 分类串推断 (category, tags)。"""
    t = type_str or ""
    if "博物馆" in t:
        return "博物馆", ["历史", "艺术"]
    if "公园" in t:
        return "公园", ["自然", "亲子"]
    if "寺庙" in t or "道观" in t:
        return "寺庙", ["历史", "文化"]
    if "步行街" in t or "商业街" in t:
        return "街区", ["美食", "夜游", "街巷"]
    if "世界遗产" in t:
        return "景点", ["历史", "文化"]
    if "红色景区" in t or "纪念馆" in t:
        return "纪念馆", ["历史"]
    if "剧场" in t or "影剧院" in t:
        return "剧场", ["艺术", "夜游"]
    if "广场" in t:
        return "广场", ["亲子", "夜景"]
    return "景点", ["自然", "历史"]


def _infer_duration(category: str) -> int:
    return {
        "博物馆": 90,
        "公园": 120,
        "寺庙": 90,
        "街区": 120,
        "剧场": 150,
        "纪念馆": 60,
        "广场": 60,
        "景点": 120,
    }.get(category, 120)


# 门票价格档位（元，按类别估算；高德基础 POI 搜索不含票价，详情接口含真实 cost）
_PRICE_BY_CATEGORY: dict[str, float] = {
    "博物馆": 30.0,
    "公园": 10.0,
    "寺庙": 25.0,
    "街区": 0.0,
    "剧场": 120.0,
    "纪念馆": 0.0,
    "广场": 0.0,
    "景点": 50.0,
}

# 基础评分档位（按类别；详情接口提供真实 rating 时优先）
_RATING_BY_CATEGORY: dict[str, float] = {
    "博物馆": 4.7,
    "公园": 4.4,
    "寺庙": 4.6,
    "街区": 4.5,
    "剧场": 4.6,
    "纪念馆": 4.6,
    "广场": 4.3,
    "景点": 4.5,
}


def poi_to_resource(poi: dict[str, Any], city: str, index: int = 0) -> dict[str, Any]:
    """把高德 POI 映射为与 db.list_resources 结构一致的 resource 字典。"""
    type_str = poi.get("type") or ""
    category, tags = _infer_category_tags(type_str)
    name = poi.get("name") or ""
    heat = max(45.0, 90.0 - index * 1.5)
    if "世界遗产" in type_str or "国家级景点" in type_str:
        heat = min(100.0, heat + 5.0)

    # 票价：高德详情（get_poi_detail）提供真实 cost 时优先，否则按类别档位估算
    price_from = poi.get("cost")
    if price_from is None:
        price_from = _PRICE_BY_CATEGORY.get(category, 40.0)

    # 评分：高德详情提供真实 rating 时优先，否则按类别档位 + 序号微调
    rating = poi.get("rating")
    if rating is None:
        rating = _RATING_BY_CATEGORY.get(category, 4.5) + (index % 5) * 0.04
    try:
        rating = round(min(5.0, max(0.0, float(rating))), 2)
    except (TypeError, ValueError):
        rating = 4.5

    return {
        "resource_id": f"res_live_{poi.get('id') or ''}",
        "city": poi.get("adname") or city,
        "title": name,
        "category": category,
        "summary": f"{city}知名{category}（高德实时）",
        "cover_url": None,
        "price_from": price_from,
        "duration_minutes": _infer_duration(category),
        "rating": rating,
        "tags": tags,
        "heat": round(heat, 1),
        "booking_url": f"https://www.baidu.com/s?wd={urllib.parse.quote(name)}",
        "address": poi.get("address"),
        "lng": poi.get("lng"),
        "lat": poi.get("lat"),
        "tel": poi.get("tel"),
    }


def get_poi_detail(poi_id: str) -> dict[str, Any]:
    """实时查询单个 POI 详情（含图片/评分/等级/开放时间/门票）。"""
    params: dict[str, str] = {"id": poi_id, "key": AMAP_KEY, "extensions": "all"}
    data = _get_json(PLACE_DETAIL_URL + "?" + urllib.parse.urlencode(params))
    pois = data.get("pois") or []
    if not pois:
        raise AmapError("未找到该景点详情")
    p = pois[0]
    biz = p.get("biz_ext") or {}
    loc = (p.get("location") or "").split(",")

    def _to_float(v: Any) -> float | None:
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    cost = biz.get("cost")
    price = _to_float(cost[0]) if isinstance(cost, list) and cost else None

    return {
        "id": p.get("id"),
        "name": p.get("name"),
        "type": p.get("type"),
        "adname": p.get("adname"),
        "address": p.get("address"),
        "lng": loc[0] if len(loc) == 2 else "",
        "lat": loc[1] if len(loc) == 2 else "",
        "tel": p.get("tel"),
        "photos": [ph.get("url") for ph in (p.get("photos") or []) if ph.get("url")],
        "rating": _to_float(biz.get("rating")),
        "level": biz.get("level") or "",
        "opentime": biz.get("opentime2") or biz.get("open_time") or "",
        "cost": price,
    }
