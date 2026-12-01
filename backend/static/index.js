(function () {
  function showError(msg) {
    const el = Ui.qs("#form-error");
    el.textContent = msg;
    el.classList.remove("hidden");
  }

  function clearError() {
    const el = Ui.qs("#form-error");
    el.textContent = "";
    el.classList.add("hidden");
  }

  function getCheckedValues(name) {
    return Ui.qsa(`input[name="${name}"]:checked`).map((x) => x.value);
  }

  function readNumber(id) {
    const v = Ui.qs(id).value;
    if (v === "") return null;
    const n = Number(v);
    return Number.isFinite(n) ? n : null;
  }

  async function createPlan(payload) {
    const res = await fetch("/api/plans", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const details = data && data.details ? data.details : null;
      if (Array.isArray(details) && details.length) {
        const first = details[0];
        throw new Error(first && first.message ? first.message : "请求失败");
      }
      throw new Error((data && data.error) || "请求失败");
    }
    return data;
  }

  function setDefaultDate() {
    const input = Ui.qs("#depart_date");
    if (!input || input.value) return;
    const now = new Date();
    const tomorrow = new Date(now.getTime() + 24 * 60 * 60 * 1000);
    const yyyy = tomorrow.getFullYear();
    const mm = String(tomorrow.getMonth() + 1).padStart(2, "0");
    const dd = String(tomorrow.getDate()).padStart(2, "0");
    input.value = `${yyyy}-${mm}-${dd}`;
  }

  function bindSamples() {
    const container = Ui.qs("#preset-chips") || document;
    container.addEventListener("click", (e) => {
      const btn = e.target && e.target.closest ? e.target.closest("[data-sample]") : null;
      if (!btn) return;
      try {
        const sample = JSON.parse(btn.getAttribute("data-sample"));
        if (sample.origin) Ui.qs("#origin").value = sample.origin;
        if (sample.destination) Ui.qs("#destination").value = sample.destination;
        if (sample.stay_nights) Ui.qs("#stay_nights").value = String(sample.stay_nights);
        if (sample.travelers) Ui.qs("#travelers").value = String(sample.travelers);
        if (sample.budget_cap != null) Ui.qs("#budget_cap").value = String(sample.budget_cap);
        if (sample.max_price_per_night != null) Ui.qs("#max_price_per_night").value = String(sample.max_price_per_night);

        if (Array.isArray(sample.transport_modes)) {
          const want = new Set(sample.transport_modes.map((x) => String(x)));
          Ui.qsa('input[name="transport_modes"]').forEach((cb) => {
            cb.checked = want.has(cb.value);
          });
        }
      } catch {}
    });
  }

  async function loadPresets() {
    const container = Ui.qs("#preset-chips");
    if (!container) return;

    try {
      const res = await fetch("/api/presets");
      const data = await res.json().catch(() => null);
      const presets = data && Array.isArray(data.presets) ? data.presets : null;
      if (!presets || presets.length === 0) return;

      container.innerHTML = presets
        .map((p) => {
          const sample = {
            origin: p.origin,
            destination: p.destination,
            stay_nights: p.stay_nights,
            travelers: p.travelers,
            budget_cap: p.budget_cap,
            max_price_per_night: p.max_price_per_night,
            transport_modes: p.transport_modes,
          };
          return `<button type="button" class="chip" data-sample='${JSON.stringify(sample)}'>${p.label}</button>`;
        })
        .join("");
    } catch {
      // ignore, keep static chips
    }
  }

  function bindSwap() {
    const swap = Ui.qs("#swap");
    if (!swap) return;
    swap.addEventListener("click", () => {
      const o = Ui.qs("#origin");
      const d = Ui.qs("#destination");
      const tmp = o.value;
      o.value = d.value;
      d.value = tmp;
      o.focus();
    });
  }

  function bindSubmit() {
    const form = Ui.qs("#plan-form");
    const submitBtn = Ui.qs("#submit-btn");
    if (!form || !submitBtn) return;

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      Ui.setButtonLoading(submitBtn, true);

      const payload = {
        origin: Ui.qs("#origin").value.trim(),
        destination: Ui.qs("#destination").value.trim(),
        depart_date: Ui.qs("#depart_date").value,
        stay_nights: Number(Ui.qs("#stay_nights").value),
        travelers: Number(Ui.qs("#travelers").value),
        budget_cap: readNumber("#budget_cap"),
        transport_modes: getCheckedValues("transport_modes"),
        interests: getCheckedValues("interests"),
        trip_type: (Ui.qs('input[name="trip_type"]:checked') || {}).value || "one_way",
        lodging_pref: {
          max_price_per_night: readNumber("#max_price_per_night"),
        },
      };

      try {
        const plan = await createPlan(payload);
        window.location.href = `/plan/${plan.plan_id}`;
      } catch (err) {
        showError(err && err.message ? err.message : "生成失败，请重试");
        Ui.setButtonLoading(submitBtn, false);
      }
    });
  }

  function escapeHtml(str) {
    return String(str || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  async function loadHeritage() {
    const box = Ui.qs("#heritage-showcase");
    if (!box) return;
    try {
      const res = await fetch(`/api/resources?tag=${encodeURIComponent("非遗")}&limit=4`);
      const data = await res.json().catch(() => null);
      const items = data && Array.isArray(data.resources) ? data.resources : [];
      if (!items.length) {
        box.innerHTML = "";
        return;
      }
      box.innerHTML = items
        .map((r) => {
          const cover = r.cover_url
            ? `<img src="${escapeHtml(r.cover_url)}" alt="${escapeHtml(r.title || "")}" class="h-full w-full object-cover" loading="lazy" onerror="this.onerror=null;this.src='https://picsum.photos/seed/${encodeURIComponent(r.resource_id || "")}/1200/800'" />`
            : `<div class="flex h-full w-full items-center justify-center text-xs font-semibold text-muted-foreground">${escapeHtml(r.category || "")}</div>`;
          return `
            <a href="/resource/${encodeURIComponent(r.resource_id || "")}?back=${encodeURIComponent("/")}" class="group overflow-hidden rounded-2xl border border-border bg-card shadow-soft transition hover:bg-muted/40">
              <div class="relative aspect-[16/10] overflow-hidden border-b border-border bg-muted">
                ${cover}
                <div class="absolute left-3 top-3">
                  <span class="heritage-badge shadow-md">
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>
                    非遗
                  </span>
                </div>
              </div>
              <div class="p-4">
                <div class="font-heading text-sm font-semibold tracking-tight">${escapeHtml(r.title || "")}</div>
                <div class="mt-1 text-xs text-muted-foreground">${escapeHtml(r.city || "")}</div>
              </div>
            </a>
          `;
        })
        .join("");
    } catch {
      box.innerHTML = "";
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    setDefaultDate();
    bindSamples();
    loadPresets();
    bindSwap();
    bindSubmit();
    loadHeritage();
  });
})();
