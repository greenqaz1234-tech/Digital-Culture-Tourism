(function () {
  const R = window.__RESOURCE__ || {};

  function escapeHtml(str) {
    return String(str || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function fmtDistance(m) {
    const n = Number(m);
    if (!Number.isFinite(n)) return "";
    return n < 1000 ? `${Math.round(n)}米` : `${(n / 1000).toFixed(1)}公里`;
  }

  async function fetchJson(url) {
    const res = await fetch(url);
    const data = await res.json().catch(() => null);
    if (!res.ok) throw new Error((data && data.error) || "获取失败");
    return data;
  }

  function renderPoiError(msg) {
    const box = document.getElementById("amap-poi");
    if (box) {
      box.innerHTML = `<div class="rounded-xl border border-border bg-muted p-3 text-xs text-muted-foreground">${escapeHtml(msg)}</div>`;
    }
  }

  async function loadPoi() {
    const box = document.getElementById("amap-poi");
    if (!box) return;
    if (!R.title) {
      renderPoiError("暂无标题信息");
      return;
    }
    const params = new URLSearchParams({ keywords: R.title });
    if (R.city) params.set("city", R.city);
    try {
      const data = await fetchJson(`/api/amap/poi?${params.toString()}`);
      const pois = data.pois || [];
      if (!pois.length) {
        renderPoiError("未找到相关 POI");
        return;
      }
      const p = pois[0];
      const parts = [];
      if (p.address) {
        parts.push(`<div class="flex items-start gap-2"><span class="shrink-0 text-muted-foreground">地址</span><span>${escapeHtml(p.address)}</span></div>`);
      }
      if (p.tel) {
        parts.push(`<div class="flex items-start gap-2"><span class="shrink-0 text-muted-foreground">电话</span><span>${escapeHtml(p.tel)}</span></div>`);
      }
      box.innerHTML = `
        <div class="rounded-xl border border-primary/30 bg-primary/5 p-3">
          <div class="flex items-center gap-2">
            <span class="inline-flex items-center rounded-full bg-primary/10 px-2 py-0.5 text-xs font-semibold">高德实时</span>
            <span class="text-sm font-semibold">${escapeHtml(p.name || R.title)}</span>
          </div>
          <div class="mt-2 grid gap-1.5 text-xs leading-5">${parts.join("") || '<span class="text-muted-foreground">暂无地址/电话信息</span>'}</div>
        </div>
      `;
    } catch (err) {
      renderPoiError(err && err.message ? err.message : "获取失败");
    }
  }

  function loadAround() {
    const tabsBox = document.getElementById("amap-around-tabs");
    const box = document.getElementById("amap-around");
    if (!tabsBox || !box) return;

    const lng = R.lng;
    const lat = R.lat;
    if (!lng || !lat) {
      box.innerHTML = `<div class="rounded-xl border border-border bg-muted p-3 text-xs text-muted-foreground">该资源暂无坐标，无法查询周边。</div>`;
      return;
    }

    const categories = ["美食", "酒店", "交通"];
    tabsBox.innerHTML = categories
      .map((c, i) => `<button type="button" class="amap-around-tab btn ${i === 0 ? "btn-primary" : "btn-ghost"}" data-keyword="${c}">${c}</button>`)
      .join("");

    async function load(keyword) {
      box.innerHTML = `<div class="text-xs text-muted-foreground">正在查询周边${escapeHtml(keyword)}…</div>`;
      const params = new URLSearchParams({ location: `${lng},${lat}`, keywords: keyword, offset: "6" });
      try {
        const data = await fetchJson(`/api/amap/around?${params.toString()}`);
        const pois = data.pois || [];
        if (!pois.length) {
          box.innerHTML = `<div class="rounded-xl border border-border bg-muted p-3 text-xs text-muted-foreground">周边未找到${escapeHtml(keyword)}。</div>`;
          return;
        }
        box.innerHTML = pois
          .map(
            (p) => `
              <div class="rounded-xl border border-border bg-muted/40 p-3">
                <div class="flex items-center justify-between gap-2">
                  <span class="text-sm font-semibold">${escapeHtml(p.name || "")}</span>
                  ${p.distance ? `<span class="shrink-0 text-xs text-muted-foreground">${fmtDistance(p.distance)}</span>` : ""}
                </div>
                ${p.address ? `<div class="mt-1 text-xs text-muted-foreground">${escapeHtml(p.address)}</div>` : ""}
              </div>
            `
          )
          .join("");
      } catch (err) {
        box.innerHTML = `<div class="rounded-xl border border-border bg-muted p-3 text-xs text-muted-foreground">${escapeHtml(err && err.message ? err.message : "获取失败")}</div>`;
      }
    }

    tabsBox.querySelectorAll(".amap-around-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        tabsBox.querySelectorAll(".amap-around-tab").forEach((b) => {
          b.classList.remove("btn-primary");
          b.classList.add("btn-ghost");
        });
        btn.classList.remove("btn-ghost");
        btn.classList.add("btn-primary");
        load(btn.dataset.keyword);
      });
    });

    load(categories[0]);
  }

  document.addEventListener("DOMContentLoaded", () => {
    loadPoi();
    loadAround();
  });
})();
