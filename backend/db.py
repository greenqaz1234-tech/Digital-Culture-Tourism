from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Any, Optional

from flask import Flask, current_app, g
from werkzeug.security import generate_password_hash


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS plans (
  plan_id TEXT PRIMARY KEY,
  request_hash TEXT NOT NULL,
  request_json TEXT NOT NULL,
  result_json TEXT NOT NULL,
  created_at_ts INTEGER NOT NULL,
  expires_at_ts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_plans_request_hash_expires
  ON plans(request_hash, expires_at_ts);

CREATE TABLE IF NOT EXISTS presets (
  preset_id INTEGER PRIMARY KEY AUTOINCREMENT,
  label TEXT NOT NULL,
  origin TEXT NOT NULL,
  destination TEXT NOT NULL,
  stay_nights INTEGER NOT NULL,
  travelers INTEGER NOT NULL,
  transport_modes_json TEXT NOT NULL,
  budget_cap REAL,
  max_price_per_night REAL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_presets_unique
  ON presets(label, origin, destination);

CREATE TABLE IF NOT EXISTS resources (
  resource_id TEXT PRIMARY KEY,
  city TEXT NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  summary TEXT NOT NULL,
  cover_url TEXT,
  price_from REAL,
  duration_minutes INTEGER,
  rating REAL,
  tags_json TEXT,
  heat REAL,
  booking_url TEXT,
  address TEXT,
  lng REAL,
  lat REAL,
  tel TEXT,
  created_at_ts INTEGER NOT NULL,
  status TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_resources_city_status
  ON resources(city, status);

CREATE TABLE IF NOT EXISTS itineraries (
  itinerary_id TEXT PRIMARY KEY,
  request_hash TEXT NOT NULL,
  plan_id TEXT NOT NULL,
  option_label TEXT NOT NULL,
  result_json TEXT NOT NULL,
  created_at_ts INTEGER NOT NULL,
  expires_at_ts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_itineraries_request_hash_expires
  ON itineraries(request_hash, expires_at_ts);
CREATE INDEX IF NOT EXISTS idx_itineraries_plan_expires
  ON itineraries(plan_id, expires_at_ts);

CREATE TABLE IF NOT EXISTS users (
  user_id TEXT PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL,
  created_at_ts INTEGER NOT NULL,
  status TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_users_status
  ON users(status, created_at_ts);

CREATE TABLE IF NOT EXISTS user_plans (
  user_id TEXT NOT NULL,
  plan_id TEXT NOT NULL,
  created_at_ts INTEGER NOT NULL,
  PRIMARY KEY (user_id, plan_id)
);
CREATE INDEX IF NOT EXISTS idx_user_plans_user_time
  ON user_plans(user_id, created_at_ts);

CREATE TABLE IF NOT EXISTS user_itineraries (
  user_id TEXT NOT NULL,
  itinerary_id TEXT NOT NULL,
  created_at_ts INTEGER NOT NULL,
  PRIMARY KEY (user_id, itinerary_id)
);
CREATE INDEX IF NOT EXISTS idx_user_itineraries_user_time
  ON user_itineraries(user_id, created_at_ts);

CREATE TABLE IF NOT EXISTS resource_audits (
  audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
  resource_id TEXT NOT NULL,
  action TEXT NOT NULL,
  note TEXT,
  created_at_ts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_resource_audits_resource_time
  ON resource_audits(resource_id, created_at_ts);
CREATE INDEX IF NOT EXISTS idx_resource_audits_time
  ON resource_audits(created_at_ts);
"""


DEFAULT_PRESETS: list[dict[str, Any]] = [
    {
        "label": "北京 → 青岛",
        "origin": "北京",
        "destination": "青岛",
        "stay_nights": 2,
        "travelers": 2,
        "transport_modes": ["train", "flight"],
        "budget_cap": 2000,
        "max_price_per_night": 350,
    },
    {
        "label": "上海 → 杭州",
        "origin": "上海",
        "destination": "杭州",
        "stay_nights": 1,
        "travelers": 1,
        "transport_modes": ["train"],
        "budget_cap": 1200,
        "max_price_per_night": 380,
    },
    {
        "label": "广州 → 长沙",
        "origin": "广州",
        "destination": "长沙",
        "stay_nights": 2,
        "travelers": 2,
        "transport_modes": ["train", "flight"],
        "budget_cap": 2200,
        "max_price_per_night": 320,
    },
    {
        "label": "成都 → 重庆",
        "origin": "成都",
        "destination": "重庆",
        "stay_nights": 1,
        "travelers": 2,
        "transport_modes": ["train"],
        "budget_cap": 1200,
        "max_price_per_night": 300,
    },
]


from resources_data import DEFAULT_RESOURCES
from amap_data import ALL_RESOURCES


def init_app(app: Flask) -> None:
    base_dir = Path(__file__).resolve().parent
    default_path = base_dir / "data" / "app.db"
    db_path = Path(os.environ.get("DATABASE_PATH", str(default_path))).resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    app.config.setdefault("DATABASE_PATH", str(db_path))

    with app.app_context():
        init_db()

    app.teardown_appcontext(close_db)


def get_db() -> sqlite3.Connection:
    conn: Optional[sqlite3.Connection] = g.get("db")
    if conn is None:
        conn = sqlite3.connect(
            current_app.config["DATABASE_PATH"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        conn.row_factory = sqlite3.Row
        g.db = conn
    return conn


def close_db(_exc: Exception | None = None) -> None:
    conn: Optional[sqlite3.Connection] = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db() -> None:
    conn = sqlite3.connect(current_app.config["DATABASE_PATH"])
    try:
        conn.executescript(SCHEMA_SQL)
        _migrate_db(conn)
        _seed_presets(conn)
        _seed_resources(conn)
        _seed_default_admin(conn)
        conn.commit()
    finally:
        conn.close()


def _migrate_db(conn: sqlite3.Connection) -> None:
    conn.row_factory = sqlite3.Row
    _ensure_users_role_column(conn)
    _ensure_resource_tags_columns(conn)


def _ensure_users_role_column(conn: sqlite3.Connection) -> None:
    try:
        cols = [row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()]
    except sqlite3.OperationalError:
        return
    if "role" in cols:
        return
    conn.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")


def _ensure_resource_tags_columns(conn: sqlite3.Connection) -> None:
    try:
        cols = [row["name"] for row in conn.execute("PRAGMA table_info(resources)").fetchall()]
    except sqlite3.OperationalError:
        return
    if "tags_json" not in cols:
        conn.execute("ALTER TABLE resources ADD COLUMN tags_json TEXT")
    if "heat" not in cols:
        conn.execute("ALTER TABLE resources ADD COLUMN heat REAL")
    for col, typ in (("address", "TEXT"), ("lng", "REAL"), ("lat", "REAL"), ("tel", "TEXT")):
        if col not in cols:
            conn.execute(f"ALTER TABLE resources ADD COLUMN {col} {typ}")


def _seed_default_admin(conn: sqlite3.Connection) -> None:
    conn.row_factory = sqlite3.Row
    username = str(os.environ.get("DEFAULT_ADMIN_USERNAME") or "admin").strip() or "admin"
    password = str(os.environ.get("DEFAULT_ADMIN_PASSWORD") or "admin123456")
    now_ts = int(time.time())

    row = conn.execute("SELECT user_id, role FROM users WHERE username = ?", (username,)).fetchone()
    if row:
        current_role = "user"
        try:
            current_role = str(row["role"] or "user")
        except Exception:
            current_role = "user"
        if current_role != "admin":
            conn.execute("UPDATE users SET role = 'admin' WHERE username = ?", (username,))
        return

    user_id = f"usr_{uuid4_hex(12)}"
    conn.execute(
        """
        INSERT INTO users (user_id, username, password_hash, role, created_at_ts, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, username, generate_password_hash(password), "admin", now_ts, "active"),
    )


def _seed_presets(conn: sqlite3.Connection) -> None:
    for preset in DEFAULT_PRESETS:
        conn.execute(
            """
            INSERT OR IGNORE INTO presets
              (label, origin, destination, stay_nights, travelers, transport_modes_json, budget_cap, max_price_per_night)
            VALUES
              (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                preset["label"],
                preset["origin"],
                preset["destination"],
                int(preset["stay_nights"]),
                int(preset["travelers"]),
                json.dumps(preset["transport_modes"], ensure_ascii=False),
                float(preset["budget_cap"]) if preset.get("budget_cap") is not None else None,
                float(preset["max_price_per_night"]) if preset.get("max_price_per_night") is not None else None,
            ),
        )


def _to_float(v: object) -> object:
    if v in (None, ""):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _seed_resources(conn: sqlite3.Connection) -> None:
    now_ts = int(time.time())
    for resource in ALL_RESOURCES():
        tags = resource.get("tags") or []
        conn.execute(
            """
            INSERT INTO resources
              (resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, address, lng, lat, tel, created_at_ts, status)
            VALUES
              (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(resource_id) DO UPDATE SET
              city = excluded.city,
              title = excluded.title,
              category = excluded.category,
              summary = excluded.summary,
              cover_url = excluded.cover_url,
              price_from = excluded.price_from,
              duration_minutes = excluded.duration_minutes,
              rating = excluded.rating,
              tags_json = excluded.tags_json,
              heat = excluded.heat,
              booking_url = excluded.booking_url,
              address = excluded.address,
              lng = excluded.lng,
              lat = excluded.lat,
              tel = excluded.tel
            """,
            (
                resource["resource_id"],
                resource["city"],
                resource["title"],
                resource["category"],
                resource["summary"],
                resource.get("cover_url"),
                _to_float(resource.get("price_from")),
                int(resource["duration_minutes"]) if resource.get("duration_minutes") is not None else None,
                _to_float(resource.get("rating")),
                json.dumps(tags, ensure_ascii=False) if tags else None,
                _to_float(resource.get("heat")),
                resource.get("booking_url"),
                resource.get("address") or None,
                _to_float(resource.get("lng")),
                _to_float(resource.get("lat")),
                resource.get("tel") or None,
                now_ts,
                "published",
            ),
        )


def purge_expired(now_ts: int) -> int:
    db = get_db()
    cur1 = db.execute("DELETE FROM plans WHERE expires_at_ts <= ?", (int(now_ts),))
    cur2 = db.execute("DELETE FROM itineraries WHERE expires_at_ts <= ?", (int(now_ts),))
    db.commit()
    return int((cur1.rowcount or 0) + (cur2.rowcount or 0))


def find_active_plan_by_hash(request_hash: str, now_ts: int) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT result_json
        FROM plans
        WHERE request_hash = ? AND expires_at_ts > ?
        ORDER BY created_at_ts DESC
        LIMIT 1
        """,
        (request_hash, int(now_ts)),
    ).fetchone()
    if not row:
        return None
    return json.loads(row["result_json"])


def insert_plan(
    *,
    plan_id: str,
    request_hash: str,
    request_obj: dict[str, Any],
    result_obj: dict[str, Any],
    created_at_ts: int,
    expires_at_ts: int,
) -> None:
    db = get_db()
    db.execute(
        """
        INSERT INTO plans
          (plan_id, request_hash, request_json, result_json, created_at_ts, expires_at_ts)
        VALUES
          (?, ?, ?, ?, ?, ?)
        """,
        (
            plan_id,
            request_hash,
            json.dumps(request_obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
            json.dumps(result_obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
            int(created_at_ts),
            int(expires_at_ts),
        ),
    )
    db.commit()


def get_plan(plan_id: str, now_ts: int) -> tuple[dict[str, Any] | None, str | None]:
    db = get_db()
    row = db.execute(
        "SELECT result_json, expires_at_ts FROM plans WHERE plan_id = ?",
        (plan_id,),
    ).fetchone()
    if not row:
        return None, "not_found"
    if int(row["expires_at_ts"]) <= int(now_ts):
        return None, "expired"
    return json.loads(row["result_json"]), None


def list_presets(limit: int = 12) -> list[dict[str, Any]]:
    db = get_db()
    rows = db.execute(
        """
        SELECT label, origin, destination, stay_nights, travelers, transport_modes_json, budget_cap, max_price_per_night
        FROM presets
        ORDER BY preset_id ASC
        LIMIT ?
        """,
        (int(limit),),
    ).fetchall()

    presets: list[dict[str, Any]] = []
    for row in rows:
        presets.append(
            {
                "label": row["label"],
                "origin": row["origin"],
                "destination": row["destination"],
                "stay_nights": int(row["stay_nights"]),
                "travelers": int(row["travelers"]),
                "transport_modes": json.loads(row["transport_modes_json"] or "[]"),
                "budget_cap": row["budget_cap"],
                "max_price_per_night": row["max_price_per_night"],
            }
        )
    return presets


def list_resources(
    *,
    city: str | None = None,
    categories: list[str] | None = None,
    tag: str | None = None,
    limit: int = 24,
) -> list[dict[str, Any]]:
    db = get_db()

    where_parts: list[str] = ["status = 'published'"]
    params: list[Any] = []

    if city:
        where_parts.append("(city = ? OR city = '通用')")
        params.append(str(city).strip())

    if categories:
        cats = [c.strip() for c in categories if str(c).strip()]
        if cats:
            placeholders = ",".join(["?"] * len(cats))
            where_parts.append(f"category IN ({placeholders})")
            params.extend(cats)

    if tag:
        where_parts.append("tags_json LIKE ?")
        params.append(f"%{str(tag).strip()}%")

    where_sql = " AND ".join(where_parts)
    rows = db.execute(
        f"""
        SELECT resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, address, lng, lat, tel
        FROM resources
        WHERE {where_sql}
        ORDER BY rating DESC, created_at_ts DESC
        LIMIT ?
        """,
        (*params, int(limit)),
    ).fetchall()

    out: list[dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "resource_id": row["resource_id"],
                "city": row["city"],
                "title": row["title"],
                "category": row["category"],
                "summary": row["summary"],
                "cover_url": row["cover_url"],
                "price_from": row["price_from"],
                "duration_minutes": row["duration_minutes"],
                "rating": row["rating"],
                "tags": json.loads(row["tags_json"] or "[]"),
                "heat": row["heat"],
                "booking_url": row["booking_url"],
                "address": row["address"],
                "lng": row["lng"],
                "lat": row["lat"],
                "tel": row["tel"],
            }
        )
    return out


def get_resource(resource_id: str) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, address, lng, lat, tel
        FROM resources
        WHERE resource_id = ? AND status = 'published'
        """,
        (resource_id,),
    ).fetchone()
    if not row:
        return None
    return {
        "resource_id": row["resource_id"],
        "city": row["city"],
        "title": row["title"],
        "category": row["category"],
        "summary": row["summary"],
        "cover_url": row["cover_url"],
        "price_from": row["price_from"],
        "duration_minutes": row["duration_minutes"],
        "rating": row["rating"],
        "tags": json.loads(row["tags_json"] or "[]"),
        "heat": row["heat"],
        "booking_url": row["booking_url"],
        "address": row["address"],
        "lng": row["lng"],
        "lat": row["lat"],
        "tel": row["tel"],
    }


def get_resource_any(resource_id: str) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, address, lng, lat, tel, created_at_ts, status
        FROM resources
        WHERE resource_id = ?
        """,
        (resource_id,),
    ).fetchone()
    if not row:
        return None
    return {
        "resource_id": row["resource_id"],
        "city": row["city"],
        "title": row["title"],
        "category": row["category"],
        "summary": row["summary"],
        "cover_url": row["cover_url"],
        "price_from": row["price_from"],
        "duration_minutes": row["duration_minutes"],
        "rating": row["rating"],
        "tags": json.loads(row["tags_json"] or "[]"),
        "heat": row["heat"],
        "booking_url": row["booking_url"],
        "address": row["address"],
        "lng": row["lng"],
        "lat": row["lat"],
        "tel": row["tel"],
        "created_at_ts": int(row["created_at_ts"]),
        "status": row["status"],
    }


def parse_resource_form(form: Any) -> dict[str, Any]:
    def _text(key: str, *, required: bool = False, max_len: int = 2000) -> str:
        value = str(form.get(key) or "").strip()
        if required and not value:
            raise ValueError(f"{key} 不能为空")
        if not value:
            return ""
        return value[:max_len]

    def _float(key: str, *, min_val: float | None = None, max_val: float | None = None) -> float | None:
        raw = str(form.get(key) or "").strip()
        if not raw:
            return None
        try:
            val = float(raw)
        except ValueError as exc:
            raise ValueError(f"{key} 格式不正确") from exc
        if min_val is not None and val < min_val:
            raise ValueError(f"{key} 不合法")
        if max_val is not None and val > max_val:
            raise ValueError(f"{key} 不合法")
        return float(val)

    def _int(key: str, *, min_val: int | None = None, max_val: int | None = None) -> int | None:
        raw = str(form.get(key) or "").strip()
        if not raw:
            return None
        try:
            val = int(raw)
        except ValueError as exc:
            raise ValueError(f"{key} 格式不正确") from exc
        if min_val is not None and val < min_val:
            raise ValueError(f"{key} 不合法")
        if max_val is not None and val > max_val:
            raise ValueError(f"{key} 不合法")
        return int(val)

    resource_id = _text("resource_id", max_len=80)
    if resource_id and len(resource_id) < 3:
        raise ValueError("resource_id 太短")

    city = _text("city", required=True, max_len=40)
    title = _text("title", required=True, max_len=80)
    category = _text("category", required=True, max_len=24)
    summary = _text("summary", required=True, max_len=500)
    cover_url = _text("cover_url", max_len=800)
    booking_url = _text("booking_url", max_len=800)

    tags_raw = _text("tags", max_len=400)
    tags = [
        t.strip()
        for t in tags_raw.replace("，", ",").replace("、", ",").replace(" ", ",").split(",")
        if t.strip()
    ] if tags_raw else []

    price_from = _float("price_from", min_val=0, max_val=1_000_000)
    duration_minutes = _int("duration_minutes", min_val=0, max_val=24 * 60)
    rating = _float("rating", min_val=0, max_val=5)
    heat = _float("heat", min_val=0, max_val=100)

    return {
        "resource_id": resource_id or None,
        "city": city,
        "title": title,
        "category": category,
        "summary": summary,
        "cover_url": cover_url or None,
        "price_from": price_from,
        "duration_minutes": duration_minutes,
        "rating": rating,
        "tags": tags,
        "heat": heat,
        "booking_url": booking_url or None,
    }


def create_resource(payload: dict[str, Any], *, now_ts: int, status: str = "pending") -> str:
    rid = str(payload.get("resource_id") or "").strip()
    if not rid:
        rid = f"res_{uuid4_hex(12)}"

    db = get_db()
    try:
        db.execute(
            """
            INSERT INTO resources
              (resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, created_at_ts, status)
            VALUES
              (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rid,
                payload["city"],
                payload["title"],
                payload["category"],
                payload["summary"],
                payload.get("cover_url"),
                payload.get("price_from"),
                payload.get("duration_minutes"),
                payload.get("rating"),
                json.dumps(payload.get("tags") or [], ensure_ascii=False),
                payload.get("heat"),
                payload.get("booking_url"),
                int(now_ts),
                str(status),
            ),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("resource_id 已存在") from exc
    return rid


def update_resource(resource_id: str, *, payload: dict[str, Any], now_ts: int) -> bool:
    db = get_db()
    cur = db.execute(
        """
        UPDATE resources
        SET city = ?, title = ?, category = ?, summary = ?, cover_url = ?, price_from = ?, duration_minutes = ?, rating = ?, tags_json = ?, heat = ?, booking_url = ?
        WHERE resource_id = ?
        """,
        (
            payload["city"],
            payload["title"],
            payload["category"],
            payload["summary"],
            payload.get("cover_url"),
            payload.get("price_from"),
            payload.get("duration_minutes"),
            payload.get("rating"),
            json.dumps(payload.get("tags") or [], ensure_ascii=False),
            payload.get("heat"),
            payload.get("booking_url"),
            resource_id,
        ),
    )
    db.commit()
    return bool(cur.rowcount)


def set_resource_status(resource_id: str, *, status: str, now_ts: int) -> bool:
    db = get_db()
    cur = db.execute(
        "UPDATE resources SET status = ? WHERE resource_id = ?",
        (str(status), resource_id),
    )
    db.commit()
    return bool(cur.rowcount)


def list_admin_resources(
    *,
    status: str | None = None,
    city: str | None = None,
    q: str | None = None,
    limit: int = 40,
) -> list[dict[str, Any]]:
    db = get_db()

    where_parts: list[str] = ["1 = 1"]
    params: list[Any] = []

    if status:
        where_parts.append("status = ?")
        params.append(str(status).strip())

    if city:
        where_parts.append("(city = ? OR city = '通用')")
        params.append(str(city).strip())

    if q:
        query = f"%{str(q).strip()}%"
        where_parts.append("(resource_id LIKE ? OR title LIKE ? OR summary LIKE ?)")
        params.extend([query, query, query])

    where_sql = " AND ".join(where_parts)
    rows = db.execute(
        f"""
        SELECT resource_id, city, title, category, summary, cover_url, price_from, duration_minutes, rating, tags_json, heat, booking_url, address, lng, lat, tel, created_at_ts, status
        FROM resources
        WHERE {where_sql}
        ORDER BY created_at_ts DESC
        LIMIT ?
        """,
        (*params, int(limit)),
    ).fetchall()

    out: list[dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "resource_id": row["resource_id"],
                "city": row["city"],
                "title": row["title"],
                "category": row["category"],
                "summary": row["summary"],
                "cover_url": row["cover_url"],
                "price_from": row["price_from"],
                "duration_minutes": row["duration_minutes"],
                "rating": row["rating"],
                "tags": json.loads(row["tags_json"] or "[]"),
                "heat": row["heat"],
                "booking_url": row["booking_url"],
                "address": row["address"],
                "lng": row["lng"],
                "lat": row["lat"],
                "tel": row["tel"],
                "created_at_ts": int(row["created_at_ts"]),
                "status": row["status"],
            }
        )
    return out


def count_resources_by_status() -> dict[str, int]:
    db = get_db()
    rows = db.execute("SELECT status, COUNT(*) AS c FROM resources GROUP BY status").fetchall()
    out: dict[str, int] = {}
    for row in rows:
        out[str(row["status"])] = int(row["c"])
    return out


def add_resource_audit(*, resource_id: str, action: str, note: str | None, now_ts: int) -> None:
    db = get_db()
    db.execute(
        "INSERT INTO resource_audits(resource_id, action, note, created_at_ts) VALUES (?, ?, ?, ?)",
        (resource_id, str(action), (str(note).strip() if note else None), int(now_ts)),
    )
    db.commit()


def list_resource_audits(*, resource_id: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    db = get_db()
    where = ""
    params: list[Any] = []
    if resource_id:
        where = "WHERE a.resource_id = ?"
        params.append(str(resource_id))

    rows = db.execute(
        f"""
        SELECT a.audit_id, a.resource_id, a.action, a.note, a.created_at_ts,
               r.title AS resource_title, r.city AS resource_city, r.status AS resource_status
        FROM resource_audits a
        LEFT JOIN resources r ON r.resource_id = a.resource_id
        {where}
        ORDER BY a.created_at_ts DESC
        LIMIT ?
        """,
        (*params, int(limit)),
    ).fetchall()

    out: list[dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "audit_id": int(row["audit_id"]),
                "resource_id": row["resource_id"],
                "action": row["action"],
                "note": row["note"],
                "created_at_ts": int(row["created_at_ts"]),
                "resource_title": row["resource_title"],
                "resource_city": row["resource_city"],
                "resource_status": row["resource_status"],
            }
        )
    return out


def get_admin_metrics(*, now_ts: int) -> dict[str, Any]:
    db = get_db()
    resources_by_status = count_resources_by_status()

    plans_active = db.execute("SELECT COUNT(*) AS c FROM plans WHERE expires_at_ts > ?", (int(now_ts),)).fetchone()["c"]
    itineraries_active = db.execute(
        "SELECT COUNT(*) AS c FROM itineraries WHERE expires_at_ts > ?",
        (int(now_ts),),
    ).fetchone()["c"]

    top_cities_rows = db.execute(
        """
        SELECT city, COUNT(*) AS c
        FROM resources
        WHERE city <> '通用'
        GROUP BY city
        ORDER BY c DESC
        LIMIT 6
        """
    ).fetchall()
    top_cities = [{"city": row["city"], "count": int(row["c"])} for row in top_cities_rows]

    return {
        "plans_active": int(plans_active),
        "itineraries_active": int(itineraries_active),
        "resources_by_status": resources_by_status,
        "resources_total": int(sum(resources_by_status.values())),
        "top_cities": top_cities,
    }


def uuid4_hex(length: int = 12) -> str:
    import uuid

    return uuid.uuid4().hex[: int(length)]


def get_user(user_id: str) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT user_id, username, password_hash, role, status, created_at_ts
        FROM users
        WHERE user_id = ?
        """,
        (str(user_id),),
    ).fetchone()
    if not row:
        return None
    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "password_hash": row["password_hash"],
        "role": row["role"],
        "status": row["status"],
        "created_at_ts": int(row["created_at_ts"]),
    }


def get_user_by_username(username: str) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT user_id, username, password_hash, role, status, created_at_ts
        FROM users
        WHERE username = ?
        """,
        (str(username).strip(),),
    ).fetchone()
    if not row:
        return None
    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "password_hash": row["password_hash"],
        "role": row["role"],
        "status": row["status"],
        "created_at_ts": int(row["created_at_ts"]),
    }


def create_user(*, username: str, password_hash: str, now_ts: int, role: str = "user") -> dict[str, Any]:
    uname = str(username or "").strip()
    if len(uname) < 2 or len(uname) > 32:
        raise ValueError("用户名长度应为 2-32")
    if uname.lower() in {"admin", "root"}:
        raise ValueError("该用户名不可用")
    if not password_hash:
        raise ValueError("密码不合法")

    role = str(role or "user").strip().lower()
    if role not in {"user", "admin"}:
        role = "user"

    user_id = f"usr_{uuid4_hex(12)}"
    db = get_db()
    try:
        db.execute(
            """
            INSERT INTO users (user_id, username, password_hash, role, created_at_ts, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, uname, str(password_hash), role, int(now_ts), "active"),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("用户名已存在") from exc
    return {"user_id": user_id, "username": uname, "role": role, "status": "active", "created_at_ts": int(now_ts)}


def link_user_plan(*, user_id: str, plan_id: str, now_ts: int) -> None:
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO user_plans(user_id, plan_id, created_at_ts) VALUES (?, ?, ?)",
        (str(user_id), str(plan_id), int(now_ts)),
    )
    db.commit()


def link_user_itinerary(*, user_id: str, itinerary_id: str, now_ts: int) -> None:
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO user_itineraries(user_id, itinerary_id, created_at_ts) VALUES (?, ?, ?)",
        (str(user_id), str(itinerary_id), int(now_ts)),
    )
    db.commit()


def list_user_plans(*, user_id: str, now_ts: int, limit: int = 20) -> list[dict[str, Any]]:
    db = get_db()
    rows = db.execute(
        """
        SELECT p.plan_id, p.result_json, p.expires_at_ts, up.created_at_ts
        FROM user_plans up
        JOIN plans p ON p.plan_id = up.plan_id
        WHERE up.user_id = ? AND p.expires_at_ts > ?
        ORDER BY up.created_at_ts DESC
        LIMIT ?
        """,
        (str(user_id), int(now_ts), int(limit)),
    ).fetchall()

    out: list[dict[str, Any]] = []
    for row in rows:
        obj = json.loads(row["result_json"])
        summary = obj.get("summary") or {}
        cheap = None
        for o in obj.get("options") or []:
            if o.get("label") == "cheap":
                cheap = o
                break
        out.append(
            {
                "plan_id": row["plan_id"],
                "route": summary.get("route"),
                "origin": summary.get("origin"),
                "destination": summary.get("destination"),
                "depart_date": summary.get("depart_date"),
                "nights": summary.get("nights"),
                "travelers": summary.get("travelers"),
                "total_price": (cheap or {}).get("total_price"),
                "expires_at_ts": int(row["expires_at_ts"]),
                "created_at_ts": int(row["created_at_ts"]),
            }
        )
    return out


def list_user_itineraries(*, user_id: str, now_ts: int, limit: int = 20) -> list[dict[str, Any]]:
    db = get_db()
    rows = db.execute(
        """
        SELECT i.itinerary_id, i.result_json, i.expires_at_ts, ui.created_at_ts
        FROM user_itineraries ui
        JOIN itineraries i ON i.itinerary_id = ui.itinerary_id
        WHERE ui.user_id = ? AND i.expires_at_ts > ?
        ORDER BY ui.created_at_ts DESC
        LIMIT ?
        """,
        (str(user_id), int(now_ts), int(limit)),
    ).fetchall()

    out: list[dict[str, Any]] = []
    for row in rows:
        obj = json.loads(row["result_json"])
        summary = obj.get("summary") or {}
        selected = obj.get("selected") or {}
        out.append(
            {
                "itinerary_id": row["itinerary_id"],
                "route": summary.get("route"),
                "origin": summary.get("origin"),
                "destination": summary.get("destination"),
                "depart_date": summary.get("depart_date"),
                "nights": summary.get("nights"),
                "travelers": summary.get("travelers"),
                "label": selected.get("label"),
                "total_price": selected.get("total_price"),
                "expires_at_ts": int(row["expires_at_ts"]),
                "created_at_ts": int(row["created_at_ts"]),
            }
        )
    return out


def find_active_itinerary_by_hash(request_hash: str, now_ts: int) -> dict[str, Any] | None:
    db = get_db()
    row = db.execute(
        """
        SELECT result_json
        FROM itineraries
        WHERE request_hash = ? AND expires_at_ts > ?
        ORDER BY created_at_ts DESC
        LIMIT 1
        """,
        (request_hash, int(now_ts)),
    ).fetchone()
    if not row:
        return None
    return json.loads(row["result_json"])


def insert_itinerary(
    *,
    itinerary_id: str,
    request_hash: str,
    plan_id: str,
    option_label: str,
    result_obj: dict[str, Any],
    created_at_ts: int,
    expires_at_ts: int,
) -> None:
    db = get_db()
    db.execute(
        """
        INSERT INTO itineraries
          (itinerary_id, request_hash, plan_id, option_label, result_json, created_at_ts, expires_at_ts)
        VALUES
          (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            itinerary_id,
            request_hash,
            plan_id,
            option_label,
            json.dumps(result_obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
            int(created_at_ts),
            int(expires_at_ts),
        ),
    )
    db.commit()


def get_itinerary(itinerary_id: str, now_ts: int) -> tuple[dict[str, Any] | None, str | None]:
    db = get_db()
    row = db.execute(
        "SELECT result_json, expires_at_ts FROM itineraries WHERE itinerary_id = ?",
        (itinerary_id,),
    ).fetchone()
    if not row:
        return None, "not_found"
    if int(row["expires_at_ts"]) <= int(now_ts):
        return None, "expired"
    return json.loads(row["result_json"]), None
