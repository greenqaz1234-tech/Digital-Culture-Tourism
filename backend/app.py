from __future__ import annotations

import hashlib
import json
import os
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.exceptions import BadRequest, NotFound

import amap_client
import db
from itinerary import build_itinerary
from planner import build_plan
from entropy import entropy_weights


BASE_DIR = Path(__file__).resolve().parent


def _amap_int_arg(name: str, default: int, lo: int, hi: int):
    """解析高德接口的整型查询参数，返回 (value, error)。"""
    raw = (request.args.get(name) or "").strip()
    if not raw:
        return default, None
    try:
        return max(lo, min(hi, int(raw))), None
    except ValueError:
        return None, f"{name} 必须是整数"


def _destination_resources(destination: str):
    """目的地景点来源：实时高德景点 + 本地非遗补充 + 离线兜底。"""
    destination = (destination or "").strip()
    local = db.list_resources(city=destination or None, limit=80)

    live: list[dict] = []
    try:
        data = amap_client.search_attractions(destination, offset=30)
        live = [amap_client.poi_to_resource(p, destination, i) for i, p in enumerate(data.get("pois") or [])]
    except Exception:
        live = []

    if not live:
        return local

    heritage = [r for r in local if "非遗" in (r.get("tags") or [])]
    merged: list[dict] = []
    seen: set[str] = set()
    for r in live + heritage:
        key = str(r.get("title") or "").strip() or r.get("resource_id")
        if not key or key in seen:
            continue
        seen.add(key)
        merged.append(r)

    return merged[:80]


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["JSON_AS_ASCII"] = False
    app.json.ensure_ascii = False  # Flask 2.3+

    db.init_app(app)

    def _ensure_csrf_token() -> str:
        token = session.get("csrf_token")
        if not token:
            token = secrets.token_urlsafe(32)
            session["csrf_token"] = token
        return str(token)

    def _require_csrf() -> None:
        token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
        if not token or str(token) != str(session.get("csrf_token") or ""):
            raise BadRequest("csrf_failed")

    def _current_user() -> dict[str, str] | None:
        user_id = session.get("user_id")
        if not user_id:
            return None
        user = db.get_user(str(user_id))
        if not user or user.get("status") != "active":
            session.pop("user_id", None)
            session.pop("username", None)
            return None
        return {"user_id": user["user_id"], "username": user["username"], "role": str(user.get("role") or "user")}

    def _is_user() -> bool:
        return _current_user() is not None

    def _is_admin() -> bool:
        user = _current_user()
        return bool(user and user.get("role") == "admin")

    def admin_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not _is_user():
                return redirect(url_for("user_login", next=request.path))
            if not _is_admin():
                return render_template("auth/forbidden.html", title="需要管理员权限", message="当前账号没有管理员权限。"), 403
            _ensure_csrf_token()
            return fn(*args, **kwargs)

        return wrapper

    def user_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not _is_user():
                return redirect(url_for("user_login", next=request.path))
            _ensure_csrf_token()
            return fn(*args, **kwargs)

        return wrapper

    @app.context_processor
    def inject_globals():
        return {
            "user": _current_user(),
            "user_authed": _is_user(),
            "is_admin": _is_admin(),
            "csrf_token": _ensure_csrf_token,
        }

    @app.get("/")
    def page_index():
        return render_template("index.html")

    @app.get("/plan/<plan_id>")
    def page_plan(plan_id: str):
        return render_template("plan.html", plan_id=plan_id)

    @app.get("/itinerary/<itinerary_id>")
    def page_itinerary(itinerary_id: str):
        return render_template("itinerary.html", itinerary_id=itinerary_id)

    @app.get("/resources")
    def page_resources():
        city = (request.args.get("city") or "").strip() or None
        resources = db.list_resources(city=city, limit=1000)
        resources.sort(key=lambda r: 0 if "非遗" in (r.get("tags") or []) else 1)
        return render_template("resources.html", city=city, resources=resources)

    @app.get("/resource/<resource_id>")
    def page_resource(resource_id: str):
        resource = db.get_resource(resource_id)
        if not resource and _is_admin():
            resource = db.get_resource_any(resource_id)
        if not resource:
            raise NotFound()
        back = (request.args.get("back") or "").strip()
        if not back.startswith("/") or back.startswith("//"):
            back = ""
        return render_template("resource.html", resource=resource, back=back)

    @app.get("/resource/live/<poi_id>")
    def page_resource_live(poi_id: str):
        try:
            detail = amap_client.get_poi_detail(poi_id)
        except Exception:
            raise NotFound()
        resource = amap_client.poi_to_resource(detail, detail.get("adname") or "", index=0)
        if detail.get("photos"):
            resource["cover_url"] = detail["photos"][0]
        if detail.get("rating") is not None:
            resource["rating"] = detail["rating"]
        if detail.get("cost") is not None:
            resource["price_from"] = detail["cost"]
        if detail.get("level"):
            resource["category"] = f"{resource.get('category') or '景点'} · {detail['level']}"
        if detail.get("opentime"):
            resource["opentime"] = detail["opentime"]
        back = (request.args.get("back") or "").strip()
        if not back.startswith("/") or back.startswith("//"):
            back = ""
        return render_template("resource.html", resource=resource, back=back)

    @app.get("/login")
    def user_login():
        if _is_user():
            return redirect(url_for("page_me"))
        return render_template("auth/login.html", next=(request.args.get("next") or "/me"))

    @app.post("/login")
    def user_login_post():
        _require_csrf()
        username = str(request.form.get("username") or "").strip()
        password = str(request.form.get("password") or "")
        nxt = str(request.form.get("next") or "/me")
        if not nxt.startswith("/"):
            nxt = "/me"

        if not username or not password:
            return render_template("auth/login.html", next=nxt, error="请输入用户名与密码"), 400

        user = db.get_user_by_username(username)
        if not user or user.get("status") != "active":
            return render_template("auth/login.html", next=nxt, error="用户名或密码不正确"), 400

        if not check_password_hash(str(user.get("password_hash") or ""), password):
            return render_template("auth/login.html", next=nxt, error="用户名或密码不正确"), 400

        session["user_id"] = user["user_id"]
        session["username"] = user["username"]
        _ensure_csrf_token()
        return redirect(nxt)

    @app.get("/register")
    def user_register():
        if _is_user():
            return redirect(url_for("page_me"))
        return render_template("auth/register.html", next=(request.args.get("next") or "/me"))

    @app.post("/register")
    def user_register_post():
        _require_csrf()
        username = str(request.form.get("username") or "").strip()
        password = str(request.form.get("password") or "")
        password2 = str(request.form.get("password2") or "")
        nxt = str(request.form.get("next") or "/me")
        if not nxt.startswith("/"):
            nxt = "/me"

        if not username or not password:
            return render_template("auth/register.html", next=nxt, error="请输入用户名与密码"), 400
        if len(password) < 6:
            return render_template("auth/register.html", next=nxt, error="密码至少 6 位"), 400
        if password != password2:
            return render_template("auth/register.html", next=nxt, error="两次密码不一致"), 400

        now_ts = int(datetime.now(timezone.utc).timestamp())
        try:
            created = db.create_user(username=username, password_hash=generate_password_hash(password), now_ts=now_ts, role="user")
        except ValueError as exc:
            return render_template("auth/register.html", next=nxt, error=str(exc)), 400

        session["user_id"] = created["user_id"]
        session["username"] = created["username"]
        _ensure_csrf_token()
        return redirect(nxt)

    @app.post("/logout")
    def user_logout():
        _require_csrf()
        session.pop("user_id", None)
        session.pop("username", None)
        return redirect(url_for("page_index"))

    @app.get("/me")
    @user_required
    def page_me():
        now_ts = int(datetime.now(timezone.utc).timestamp())
        db.purge_expired(now_ts)
        user = _current_user()
        if not user:
            return redirect(url_for("user_login", next="/me"))

        plans = db.list_user_plans(user_id=user["user_id"], now_ts=now_ts, limit=20)
        itineraries = db.list_user_itineraries(user_id=user["user_id"], now_ts=now_ts, limit=20)
        return render_template("auth/me.html", user=user, plans=plans, itineraries=itineraries)

    @app.get("/admin/login")
    def admin_login():
        nxt = str(request.args.get("next") or "/admin")
        if not nxt.startswith("/"):
            nxt = "/admin"
        return redirect(url_for("user_login", next=nxt))

    @app.post("/admin/login")
    def admin_login_post():
        nxt = str(request.form.get("next") or "/admin")
        if not nxt.startswith("/"):
            nxt = "/admin"
        return redirect(url_for("user_login", next=nxt))

    @app.post("/admin/logout")
    def admin_logout():
        return user_logout()

    @app.get("/admin")
    @admin_required
    def admin_dashboard():
        now_ts = int(datetime.now(timezone.utc).timestamp())
        db.purge_expired(now_ts)
        metrics = db.get_admin_metrics(now_ts=now_ts)
        audits = db.list_resource_audits(limit=12)
        pending = db.list_admin_resources(status="pending", limit=12)
        return render_template("admin/dashboard.html", metrics=metrics, audits=audits, pending=pending)

    @app.get("/admin/model")
    @admin_required
    def admin_model():
        from resources_data import DEFAULT_RESOURCES

        result = entropy_weights(DEFAULT_RESOURCES)
        return render_template(
            "admin/model.html",
            indicator_weights=result["indicator_weights"],
            n=result["n"],
        )

    @app.get("/admin/resources")
    @admin_required
    def admin_resources():
        status = (request.args.get("status") or "").strip() or None
        city = (request.args.get("city") or "").strip() or None
        q = (request.args.get("q") or "").strip() or None
        resources = db.list_admin_resources(status=status, city=city, q=q, limit=80)
        status_counts = db.count_resources_by_status()
        return render_template(
            "admin/resources.html",
            resources=resources,
            status=status,
            city=city,
            q=q,
            status_counts=status_counts,
        )

    @app.get("/admin/resources/new")
    @admin_required
    def admin_resource_new():
        return render_template("admin/resource_form.html", mode="new", resource=None)

    @app.post("/admin/resources/new")
    @admin_required
    def admin_resource_new_post():
        _require_csrf()
        now_ts = int(datetime.now(timezone.utc).timestamp())
        try:
            payload = db.parse_resource_form(request.form)
            resource_id = db.create_resource(payload, now_ts=now_ts, status="pending")
        except ValueError as exc:
            draft = {k: request.form.get(k) for k in request.form.keys()}
            return render_template("admin/resource_form.html", mode="new", resource=draft, error=str(exc)), 400

        db.add_resource_audit(resource_id=resource_id, action="create", note="新建资源", now_ts=now_ts)
        return redirect(url_for("admin_resource_edit", resource_id=resource_id))

    @app.get("/admin/resources/<resource_id>/edit")
    @admin_required
    def admin_resource_edit(resource_id: str):
        resource = db.get_resource_any(resource_id)
        if not resource:
            raise NotFound()
        audits = db.list_resource_audits(resource_id=resource_id, limit=20)
        return render_template("admin/resource_form.html", mode="edit", resource=resource, audits=audits)

    @app.post("/admin/resources/<resource_id>/edit")
    @admin_required
    def admin_resource_edit_post(resource_id: str):
        _require_csrf()
        now_ts = int(datetime.now(timezone.utc).timestamp())
        resource = db.get_resource_any(resource_id)
        if not resource:
            raise NotFound()

        try:
            payload = db.parse_resource_form(request.form)
            ok = db.update_resource(resource_id=resource_id, payload=payload, now_ts=now_ts)
        except ValueError as exc:
            draft = {k: request.form.get(k) for k in request.form.keys()}
            draft["resource_id"] = resource_id
            draft["status"] = resource.get("status")
            audits = db.list_resource_audits(resource_id=resource_id, limit=20)
            return (
                render_template("admin/resource_form.html", mode="edit", resource=draft, audits=audits, error=str(exc)),
                400,
            )

        if not ok:
            raise NotFound()

        db.add_resource_audit(resource_id=resource_id, action="update", note="更新字段", now_ts=now_ts)
        return redirect(url_for("admin_resource_edit", resource_id=resource_id))

    @app.post("/admin/resources/<resource_id>/status")
    @admin_required
    def admin_resource_set_status(resource_id: str):
        _require_csrf()
        now_ts = int(datetime.now(timezone.utc).timestamp())
        status = str(request.form.get("status") or "").strip().lower()
        note = str(request.form.get("note") or "").strip()[:200]

        allowed = {"draft", "pending", "published", "rejected", "archived"}
        if status not in allowed:
            raise BadRequest("invalid_status")

        ok = db.set_resource_status(resource_id=resource_id, status=status, now_ts=now_ts)
        if not ok:
            raise NotFound()

        action = {
            "draft": "draft",
            "pending": "submit",
            "published": "approve",
            "rejected": "reject",
            "archived": "archive",
        }.get(status, "status")
        if not note:
            note = {
                "draft": "草稿",
                "pending": "提交审核",
                "published": "通过",
                "rejected": "驳回",
                "archived": "下架",
            }.get(status, status)
        db.add_resource_audit(resource_id=resource_id, action=action, note=note, now_ts=now_ts)

        nxt = str(request.form.get("next") or "")
        if nxt.startswith("/"):
            return redirect(nxt)
        return redirect(url_for("admin_resources"))

    @app.get("/api/health")
    def api_health():
        return jsonify(
            {
                "status": "ok",
                "time": datetime.now(timezone.utc).isoformat(),
                "db": Path(app.config["DATABASE_PATH"]).name,
            }
        )

    def _amap_error(exc: Exception) -> tuple:
        message = str(exc)
        code = 503 if "未配置 AMAP_KEY" in message else 502
        return jsonify({"error": message}), code

    @app.get("/api/amap/poi")
    def api_amap_poi():
        keywords = (request.args.get("keywords") or "").strip()
        city = (request.args.get("city") or "").strip() or None
        offset, err = _amap_int_arg("offset", 20, 1, 50)
        if err:
            return jsonify({"error": err}), 400
        page, err = _amap_int_arg("page", 1, 1, 100)
        if err:
            return jsonify({"error": err}), 400
        if not keywords:
            return jsonify({"error": "keywords 不能为空"}), 400
        try:
            return jsonify(amap_client.search_poi(keywords, city=city, offset=offset, page=page))
        except amap_client.AmapError as exc:
            return _amap_error(exc)

    @app.get("/api/amap/around")
    def api_amap_around():
        location = (request.args.get("location") or "").strip()
        keywords = (request.args.get("keywords") or "").strip() or None
        radius, err = _amap_int_arg("radius", 3000, 1, 50000)
        if err:
            return jsonify({"error": err}), 400
        offset, err = _amap_int_arg("offset", 20, 1, 50)
        if err:
            return jsonify({"error": err}), 400
        page, err = _amap_int_arg("page", 1, 1, 100)
        if err:
            return jsonify({"error": err}), 400
        if not location:
            return jsonify({"error": "location 不能为空"}), 400
        try:
            return jsonify(amap_client.search_around(location, keywords=keywords, radius=radius, offset=offset, page=page))
        except amap_client.AmapError as exc:
            return _amap_error(exc)

    @app.get("/api/amap/geocode")
    def api_amap_geocode():
        address = (request.args.get("address") or "").strip()
        city = (request.args.get("city") or "").strip() or None
        if not address:
            return jsonify({"error": "address 不能为空"}), 400
        try:
            return jsonify(amap_client.geocode(address, city=city))
        except amap_client.AmapError as exc:
            return _amap_error(exc)

    @app.get("/api/amap/route")
    def api_amap_route():
        origin = (request.args.get("origin") or "").strip()
        destination = (request.args.get("destination") or "").strip()
        mode = (request.args.get("mode") or "driving").strip().lower()
        city = (request.args.get("city") or "").strip() or None
        if mode not in ("driving", "transit", "walking"):
            return jsonify({"error": "mode 必须是 driving/transit/walking"}), 400
        if not origin or not destination:
            return jsonify({"error": "origin 与 destination 不能为空"}), 400
        try:
            return jsonify(amap_client.route(origin, destination, mode=mode, city=city))
        except amap_client.AmapError as exc:
            return _amap_error(exc)

    @app.get("/api/presets")
    def api_presets():
        try:
            limit = int(request.args.get("limit", 12))
        except ValueError:
            limit = 12
        limit = max(1, min(limit, 50))
        presets = db.list_presets(limit=limit)
        return jsonify({"presets": presets})

    @app.get("/api/resources")
    def api_resources():
        city = (request.args.get("city") or "").strip() or None
        tag = (request.args.get("tag") or "").strip() or None
        try:
            limit = int(request.args.get("limit", 12))
        except ValueError:
            limit = 12
        limit = max(1, min(limit, 60))
        resources = db.list_resources(city=city, tag=tag, limit=limit)
        return jsonify({"resources": resources})

    @app.post("/api/itineraries")
    def api_create_itinerary():
        now = datetime.now(timezone.utc)
        now_ts = int(now.timestamp())
        db.purge_expired(now_ts)

        payload = request.get_json(silent=True) or {}
        plan_id = str(payload.get("plan_id") or "").strip()
        option_label = str(payload.get("option_label") or "cheap").strip()
        if option_label not in {"cheap", "fast", "comfy", "smart"}:
            option_label = "cheap"

        if not plan_id:
            return jsonify({"error": "invalid_request", "details": [{"field": "plan_id", "message": "plan_id 不能为空"}]}), 400

        plan, err = db.get_plan(plan_id, now_ts)
        if err == "expired":
            return jsonify({"error": "expired"}), 404
        if not plan:
            return jsonify({"error": "not_found"}), 404

        destination = str((plan.get("summary") or {}).get("destination") or "").strip()
        resources = _destination_resources(destination)

        itinerary_obj = build_itinerary(plan=plan, option_label=option_label, resources=resources)

        request_fingerprint = {
            "plan_id": plan_id,
            "option_label": option_label,
            "destination": destination,
            "depart_date": (plan.get("summary") or {}).get("depart_date"),
            "nights": (plan.get("summary") or {}).get("nights"),
        }
        raw = json.dumps(request_fingerprint, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        request_hash = hashlib.sha256(raw).hexdigest()

        existing = db.find_active_itinerary_by_hash(request_hash, now_ts)
        if existing:
            user = _current_user()
            if user and existing.get("itinerary_id"):
                db.link_user_itinerary(user_id=user["user_id"], itinerary_id=str(existing["itinerary_id"]), now_ts=now_ts)
            return jsonify(existing), 200

        itinerary_id = f"itn_{uuid.uuid4().hex[:12]}"
        expires_at = now + timedelta(hours=24)
        try:
            plan_expires = plan.get("expires_at")
            if plan_expires:
                dt = datetime.fromisoformat(str(plan_expires))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                expires_at = min(expires_at, dt)
        except ValueError:
            pass

        created_at_ts = now_ts
        expires_at_ts = int(expires_at.timestamp())

        itinerary_obj["itinerary_id"] = itinerary_id
        itinerary_obj["plan_id"] = plan_id
        itinerary_obj["created_at"] = now.isoformat()
        itinerary_obj["expires_at"] = expires_at.isoformat()

        db.insert_itinerary(
            itinerary_id=itinerary_id,
            request_hash=request_hash,
            plan_id=plan_id,
            option_label=option_label,
            result_obj=itinerary_obj,
            created_at_ts=created_at_ts,
            expires_at_ts=expires_at_ts,
        )

        user = _current_user()
        if user:
            db.link_user_itinerary(user_id=user["user_id"], itinerary_id=itinerary_id, now_ts=now_ts)

        return jsonify(itinerary_obj), 201

    @app.get("/api/itineraries/<itinerary_id>")
    def api_get_itinerary(itinerary_id: str):
        now_ts = int(datetime.now(timezone.utc).timestamp())
        db.purge_expired(now_ts)
        itinerary_obj, err = db.get_itinerary(itinerary_id, now_ts)
        if err == "expired":
            return jsonify({"error": "expired"}), 404
        if not itinerary_obj:
            return jsonify({"error": "not_found"}), 404
        return jsonify(itinerary_obj)

    @app.post("/api/plans")
    def api_create_plan():
        now = datetime.now(timezone.utc)
        now_ts = int(now.timestamp())
        db.purge_expired(now_ts)

        payload = request.get_json(silent=True) or {}
        plan, errors = build_plan(payload)
        if errors:
            return (
                jsonify(
                    {
                        "error": "invalid_request",
                        "details": errors,
                    }
                ),
                400,
            )

        request_obj = plan.get("request") or {}
        raw = json.dumps(request_obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        request_hash = hashlib.sha256(raw).hexdigest()

        existing = db.find_active_plan_by_hash(request_hash, now_ts)
        if existing:
            user = _current_user()
            if user and existing.get("plan_id"):
                db.link_user_plan(user_id=user["user_id"], plan_id=str(existing["plan_id"]), now_ts=now_ts)
            return jsonify(existing), 200

        plan_id = f"pln_{uuid.uuid4().hex[:12]}"
        expires_at = now + timedelta(hours=24)
        created_at_ts = now_ts
        expires_at_ts = int(expires_at.timestamp())

        plan["plan_id"] = plan_id
        plan["created_at"] = now.isoformat()
        plan["expires_at"] = expires_at.isoformat()
        db.insert_plan(
            plan_id=plan_id,
            request_hash=request_hash,
            request_obj=request_obj,
            result_obj=plan,
            created_at_ts=created_at_ts,
            expires_at_ts=expires_at_ts,
        )

        user = _current_user()
        if user:
            db.link_user_plan(user_id=user["user_id"], plan_id=plan_id, now_ts=now_ts)

        return jsonify(plan), 201

    @app.get("/api/plans/<plan_id>")
    def api_get_plan(plan_id: str):
        now_ts = int(datetime.now(timezone.utc).timestamp())
        db.purge_expired(now_ts)
        plan, err = db.get_plan(plan_id, now_ts)
        if err == "expired":
            return jsonify({"error": "expired"}), 404
        if not plan:
            return jsonify({"error": "not_found"}), 404
        return jsonify(plan)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
