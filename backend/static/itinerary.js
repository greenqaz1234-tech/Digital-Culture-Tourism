(function () {
  function labelText(label) {
    if (label === "cheap") return "最省钱";
    if (label === "fast") return "更省时";
    if (label === "comfy") return "更舒适";
    if (label === "smart") return "智能推荐";
    return label || "方案";
  }

  function modeText(mode) {
    if (mode === "train") return "高铁/动车";
    if (mode === "flight") return "航班";
    return "交通";
  }

  function escapeHtml(str) {
    return String(str || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function sanitizeFileName(name) {
    return String(name || "")
      .replace(/[\\/:*?"<>|]/g, "_")
      .replace(/\s+/g, " ")
      .trim();
  }

  function setAsyncButton(btn, loading, loadingLabel) {
    if (!btn) return;
    const label = btn.querySelector(".btn-label") || btn;
    const spinner = btn.querySelector(".btn-spinner");

    if (loading) {
      btn.disabled = true;
      if (!btn.dataset.defaultLabel) btn.dataset.defaultLabel = label.textContent;
      label.textContent = loadingLabel || "处理中…";
      if (spinner) spinner.classList.remove("hidden");
      return;
    }

    btn.disabled = false;
    if (btn.dataset.defaultLabel) label.textContent = btn.dataset.defaultLabel;
    if (spinner) spinner.classList.add("hidden");
  }

  function renderSelectedCard(itinerary) {
    const s = itinerary.summary || {};
    const sel = itinerary.selected || {};
    const t = sel.transport || {};
    const h = sel.lodging || {};
    const b = sel.breakdown || {};
    const links = Array.isArray(sel.booking_links) ? sel.booking_links.slice(0, 3) : [];

    return `
      <div class="lg:col-span-7 rounded-2xl border border-border bg-card p-6 shadow-soft">
        <div class="flex items-start justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-2">
              <span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-1 text-xs font-semibold">
                ${labelText(sel.label)}
              </span>
              <span class="text-xs text-muted-foreground">${escapeHtml(sel.title || "")}</span>
            </div>
            <h2 class="mt-3 font-heading text-lg font-semibold tracking-tight">${escapeHtml(s.route || "行程")}</h2>
            <p class="mt-1 text-sm text-muted-foreground">
              ${[s.depart_date ? `出发：${escapeHtml(s.depart_date)}` : "", typeof s.nights === "number" ? `住宿：${s.nights} 晚` : "", typeof s.travelers === "number" ? `人数：${s.travelers}` : ""]
                .filter(Boolean)
                .join(" · ")}
            </p>
          </div>

          <div class="text-right">
            <div class="text-xs text-muted-foreground">总价</div>
            <div class="mt-1 font-heading text-2xl font-semibold tracking-tight">${Ui.formatCNY(sel.total_price)}</div>
            <div class="mt-1 text-xs text-muted-foreground">人均 ${Ui.formatCNY(sel.price_per_person)}</div>
          </div>
        </div>

        <div class="mt-5 grid gap-3 rounded-xl border border-border bg-muted p-4">
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">交通</span>
            <span class="font-semibold">${modeText(t.mode)} · ${escapeHtml(t.depart_time || "")} → ${escapeHtml(t.arrive_time || "")}</span>
          </div>
          ${
            t.return_leg
              ? `
                <div class="flex items-center justify-between text-sm">
                  <span class="text-muted-foreground">返程</span>
                  <span class="font-semibold">${modeText(t.return_leg.mode)} · ${escapeHtml(t.return_leg.depart_time || "")} → ${escapeHtml(t.return_leg.arrive_time || "")}</span>
                </div>
              `
              : ""
          }
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">住宿</span>
            <span class="font-semibold">${escapeHtml(h.name || "—")} · ¥${Number(h.price_per_night || 0)} /晚/间</span>
          </div>
        </div>

        <div class="mt-5">
          <div class="text-xs font-semibold text-muted-foreground">费用拆分</div>
          <div class="mt-2 grid gap-2 text-sm">
            <div class="flex items-center justify-between">
              <span class="text-muted-foreground">交通</span>
              <span class="font-semibold">${Ui.formatCNY(b.transport)}</span>
            </div>
            <div class="flex items-center justify-between">
              <span class="text-muted-foreground">住宿</span>
              <span class="font-semibold">${Ui.formatCNY(b.lodging)}</span>
            </div>
          </div>
        </div>

        ${
          links.length
            ? `
              <div class="mt-5 flex flex-wrap gap-2" data-export-hide>
                ${links
                  .map(
                    (l, idx) => `
                      <a
                        class="btn ${idx === 0 ? "btn-primary" : "btn-secondary"}"
                        href="${escapeHtml(l.url)}"
                        target="_blank"
                        rel="noreferrer"
                      >
                        ${escapeHtml(l.label)}
                        <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2">
                          <path d="M7 17L17 7" />
                          <path d="M8 7h9v9" />
                        </svg>
                      </a>
                    `
                  )
                  .join("")}
              </div>
            `
            : ""
        }
      </div>
    `;
  }

  function renderTipsCard(destination) {
    return `
      <div class="lg:col-span-5 rounded-2xl border border-border bg-card p-6 shadow-soft">
        <h3 class="font-heading text-lg font-semibold tracking-tight">小提示</h3>
        <ul class="mt-3 list-disc space-y-2 pl-5 text-sm text-muted-foreground">
          <li>资源卡片可直接进入详情页，查看更多信息与外链预订。</li>
          <li>如时间不够，可把下午的项目换成更近的资源。</li>
          <li>${escapeHtml(destination || "目的地")}热门点位建议提前确认开放与预约规则。</li>
        </ul>
      </div>
    `;
  }

  function renderDayItem(item) {
    const slot = escapeHtml(item.slot || "");
    if (item.kind === "resource" && item.resource) {
      const r = item.resource;
      const tags = Array.isArray(r.tags) ? r.tags : [];
      const rid = String(r.resource_id || "");
      const isLive = rid.startsWith("res_live_");
      const backPath = window.location.pathname + window.location.search;
      const href = (isLive
        ? `/resource/live/${encodeURIComponent(rid.slice("res_live_".length))}`
        : `/resource/${encodeURIComponent(rid)}`) + `?back=${encodeURIComponent(backPath)}`;
      const thumb = r.cover_url
        ? `<img src="${escapeHtml(r.cover_url)}" alt="${escapeHtml(r.title || "")}" class="h-full w-full object-cover" loading="lazy" crossorigin="anonymous" onerror="this.onerror=null;this.src='https://picsum.photos/seed/${encodeURIComponent(r.resource_id || '')}/1200/800'" />`
        : `<div class="flex h-full w-full items-center justify-center text-xs font-semibold text-muted-foreground">${escapeHtml(r.category || "")}</div>`;
      const booking = r.booking_url
        ? `
          <a class="btn btn-ghost" href="${escapeHtml(r.booking_url)}" target="_blank" rel="noreferrer" data-export-hide>
            外链
            <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M7 17L17 7" />
              <path d="M8 7h9v9" />
            </svg>
          </a>
        `
        : "";
      const routeSlot =
        r.lng != null && r.lat != null
          ? `<div class="mt-2 text-xs text-muted-foreground amap-route-slot" data-lng="${escapeHtml(r.lng)}" data-lat="${escapeHtml(r.lat)}"></div>`
          : "";
      return `
        <div class="rounded-2xl border border-border bg-background p-4">
          <div class="flex items-start gap-4">
            <div class="h-16 w-16 shrink-0 overflow-hidden rounded-xl border border-border bg-muted">
              ${thumb}
            </div>

            <div class="min-w-0 flex-1">
              <div class="text-xs font-semibold text-muted-foreground">${slot}</div>
              <a href="${href}" class="mt-1 block font-heading text-sm font-semibold tracking-tight hover:underline">
                ${escapeHtml(r.title || "")}
              </a>
              <div class="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                <span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">${escapeHtml(r.category || "")}</span>
                ${r.rating != null ? `<span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">评分 ${escapeHtml(r.rating)}</span>` : ""}
                ${r.price_from != null ? `<span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">¥${escapeHtml(r.price_from)} 起</span>` : ""}
                ${r.duration_minutes != null ? `<span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">${escapeHtml(r.duration_minutes)} 分钟</span>` : ""}
                ${typeof r.heat === "number" ? `<span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">热度 ${Math.round(r.heat)}</span>` : ""}
                ${typeof item.cultural_match === "number" ? `<span class="inline-flex items-center rounded-full border border-primary/40 bg-primary/10 px-2 py-0.5">匹配 ${Math.round(item.cultural_match * 100)}%</span>` : ""}
                ${typeof item.weight === "number" ? `<span class="inline-flex items-center rounded-full border border-ring/40 bg-ring/10 px-2 py-0.5">客观权重 ${Math.round(item.weight * 100)}</span>` : ""}
                ${typeof item.value_for_money === "number" ? `<span class="inline-flex items-center rounded-full border border-emerald-500/40 bg-emerald-500/10 px-2 py-0.5">性价比 ${Math.round(item.value_for_money * 100)}</span>` : ""}
                ${tags
                  .slice(0, 4)
                  .map((tag) => {
                    if (tag === "非遗") {
                      return `<span class="heritage-badge"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg>非遗</span>`;
                    }
                    return `<span class="inline-flex items-center rounded-full border border-border bg-muted px-2 py-0.5">${escapeHtml(tag)}</span>`;
                  })
                  .join("")}
              </div>
              <p class="mt-2 text-sm leading-6 text-muted-foreground">${escapeHtml(r.summary || "")}</p>
              ${routeSlot}
            </div>

            ${booking}
          </div>
        </div>
      `;
    }

    return `
      <div class="rounded-2xl border border-border bg-background p-4">
        <div class="text-xs font-semibold text-muted-foreground">${slot}</div>
        <div class="mt-1 font-heading text-sm font-semibold tracking-tight">${escapeHtml(item.title || "")}</div>
        <p class="mt-2 text-sm leading-6 text-muted-foreground">${escapeHtml(item.summary || "")}</p>
      </div>
    `;
  }

  function renderDay(day) {
    const items = Array.isArray(day.items) ? day.items : [];
    return `
      <article class="rounded-2xl border border-border bg-muted/40 p-5">
        <div class="flex items-baseline justify-between gap-4">
          <div class="font-heading text-base font-semibold tracking-tight">${escapeHtml(day.title || "")}</div>
          <div class="text-xs text-muted-foreground">${escapeHtml(day.date || "")}</div>
        </div>
        <div class="mt-4 grid gap-3 sm:grid-cols-2">
          ${items.map(renderDayItem).join("")}
        </div>
      </article>
    `;
  }

  function updateHeader(itinerary) {
    const s = itinerary.summary || {};
    const sel = itinerary.selected || {};

    const title = Ui.qs("#route-title");
    const sub = Ui.qs("#route-subtitle");
    title.textContent = s.route || "行程";

    const parts = [];
    if (s.depart_date) parts.push(`出发：${s.depart_date}`);
    if (typeof s.nights === "number") parts.push(`住宿：${s.nights} 晚`);
    if (s.trip_type === "round_trip") parts.push("往返");
    if (typeof s.travelers === "number") parts.push(`人数：${s.travelers}`);
    if (sel.label) parts.push(`方案：${labelText(sel.label)}`);
    if (Array.isArray(s.interests) && s.interests.length) parts.push(`兴趣：${s.interests.join(" / ")}`);
    sub.textContent = parts.length ? parts.join(" · ") : "已生成行程";

    const back = Ui.qs("#back-link");
    if (back) {
      if (itinerary.plan_id) back.href = `/plan/${encodeURIComponent(itinerary.plan_id)}`;
      const label = Ui.qs("#back-label", back);
      if (label) label.textContent = itinerary.plan_id ? "返回方案结果" : "返回首页";
    }

    const resourcesLink = Ui.qs("#resources-link");
    if (resourcesLink) {
      const destination = String(s.destination || "").trim();
      resourcesLink.href = destination ? `/resources?city=${encodeURIComponent(destination)}` : "/resources";
    }
  }

  async function fetchItinerary(itineraryId) {
    const res = await fetch(`/api/itineraries/${encodeURIComponent(itineraryId)}`);
    const data = await res.json().catch(() => null);
    if (!res.ok) throw new Error((data && data.error) || "加载失败");
    return data;
  }

  async function exportItineraryPdf(itinerary) {
    const btn = Ui.qs("#export-pdf");
    setAsyncButton(btn, true, "生成中…");
    let restore = true;

    try {
      if (!window.html2canvas) throw new Error("导出组件未加载（请检查网络）");
      if (!window.jspdf || !window.jspdf.jsPDF) throw new Error("导出组件未加载（请检查网络）");

      const target = Ui.qs("#itinerary-root") || Ui.qs("main") || document.body;

      const renderCanvas = async (hideImages) => {
        return await window.html2canvas(target, {
          backgroundColor: "#ffffff",
          scale: 2,
          useCORS: true,
          logging: false,
          onclone: (doc) => {
            doc.querySelectorAll("[data-export-hide]").forEach((el) => {
              el.style.display = "none";
            });
            doc.querySelectorAll("img").forEach((img) => {
              img.setAttribute("crossorigin", "anonymous");
              if (hideImages) img.style.display = "none";
            });
          },
        });
      };

      let canvas = await renderCanvas(false);
      let imgData;
      try {
        imgData = canvas.toDataURL("image/jpeg", 0.92);
      } catch {
        canvas = await renderCanvas(true);
        imgData = canvas.toDataURL("image/jpeg", 0.92);
      }

      const { jsPDF } = window.jspdf;
      const pdf = new jsPDF({ orientation: "p", unit: "mm", format: "a4" });

      const pageWidth = pdf.internal.pageSize.getWidth();
      const pageHeight = pdf.internal.pageSize.getHeight();
      const margin = 10;
      const printableWidth = pageWidth - margin * 2;
      const printableHeight = pageHeight - margin * 2;

      const imgHeight = (canvas.height * printableWidth) / canvas.width;

      let heightLeft = imgHeight;
      let position = margin;

      pdf.addImage(imgData, "JPEG", margin, position, printableWidth, imgHeight);
      heightLeft -= printableHeight;

      while (heightLeft > 2) {
        pdf.addPage();
        position = margin - (imgHeight - heightLeft);
        pdf.addImage(imgData, "JPEG", margin, position, printableWidth, imgHeight);
        heightLeft -= printableHeight;
      }

      const s = itinerary.summary || {};
      const filename =
        sanitizeFileName(`${s.origin || ""}-${s.destination || ""}_${s.depart_date || ""}_行程.pdf`) || "行程.pdf";
      pdf.save(filename);
    } catch (err) {
      console.error(err);
      if (!btn) throw err;
      restore = false;
      const label = btn.querySelector(".btn-label") || btn;
      label.textContent = "导出失败";
      setTimeout(() => setAsyncButton(btn, false), 1200);
    } finally {
      if (restore) setAsyncButton(btn, false);
    }
  }

  function bindActions(itinerary) {
    const exportBtn = Ui.qs("#export-pdf");
    if (exportBtn) {
      exportBtn.addEventListener("click", async () => {
        try {
          await exportItineraryPdf(itinerary);
        } catch {
          // handled inside exportItineraryPdf
        }
      });
    }

    const copyBtn = Ui.qs("#copy-link");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        const ok = await Ui.copyText(window.location.href);
        copyBtn.textContent = ok ? "已复制" : "复制失败";
        setTimeout(() => (copyBtn.textContent = "复制分享链接"), 1200);
      });
    }
  }

  function renderRouteTabs(routes, renderFn) {
    const tabsBox = Ui.qs("#route-tabs");
    if (!tabsBox) return;

    tabsBox.innerHTML = routes
      .map(
        (r, i) => `
          <button
            type="button"
            class="route-tab btn ${i === 0 ? "btn-primary" : "btn-ghost"}"
            data-route-index="${i}"
          >${escapeHtml(r.title || r.label || "")}</button>
        `
      )
      .join("");

    tabsBox.querySelectorAll(".route-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        tabsBox.querySelectorAll(".route-tab").forEach((b) => {
          b.classList.remove("btn-primary");
          b.classList.add("btn-ghost");
        });
        btn.classList.remove("btn-ghost");
        btn.classList.add("btn-primary");
        renderFn(Number(btn.dataset.routeIndex));
      });
    });
  }

  async function fetchRouteInto(el, from, to) {
    const params = new URLSearchParams({
      origin: `${from.lng},${from.lat}`,
      destination: `${to.lng},${to.lat}`,
      mode: "driving",
    });
    try {
      const res = await fetch(`/api/amap/route?${params.toString()}`);
      const data = await res.json().catch(() => null);
      if (!res.ok || !data) return;
      const km = (Number(data.distance_m) / 1000).toFixed(1);
      const min = Math.max(1, Math.round(Number(data.duration_s) / 60));
      el.textContent = `距上一站约 ${km} 公里 · 驾车 ${min} 分钟`;
    } catch {
      // 静默忽略，保留原卡片
    }
  }

  function hydrateRoutes(root) {
    const slots = Array.from((root || document).querySelectorAll(".amap-route-slot"));
    let prev = null;
    for (const slot of slots) {
      const lng = slot.dataset.lng;
      const lat = slot.dataset.lat;
      if (lng && lat) {
        if (prev) fetchRouteInto(slot, prev, { lng, lat });
        prev = { lng, lat };
      }
    }
  }

  function renderItinerary(itinerary) {
    updateHeader(itinerary);

    const s = itinerary.summary || {};
    const destination = String(s.destination || "").trim();

    const summary = Ui.qs("#itinerary-summary");
    if (summary) {
      summary.innerHTML = `${renderSelectedCard(itinerary)}${renderTipsCard(destination)}`;
    }

    const daysBox = Ui.qs("#itinerary-days");
    if (!daysBox) {
      bindActions(itinerary);
      return;
    }

    const routes = Array.isArray(itinerary.routes) ? itinerary.routes : [];
    const fallbackDays = Array.isArray(itinerary.days) ? itinerary.days : [];

    function renderRoute(idx) {
      const route = routes[idx];
      const days = Array.isArray(route.days) ? route.days : [];
      daysBox.innerHTML = days.length ? days.map(renderDay).join("") : `<div class="text-sm text-muted-foreground">暂无行程安排。</div>`;
      hydrateRoutes(daysBox);
    }

    if (routes.length) {
      renderRouteTabs(routes, renderRoute);
      renderRoute(0);
    } else if (fallbackDays.length) {
      daysBox.innerHTML = fallbackDays.map(renderDay).join("");
      hydrateRoutes(daysBox);
    } else {
      daysBox.innerHTML = `<div class="text-sm text-muted-foreground">暂无行程安排。</div>`;
    }

    bindActions(itinerary);
  }

  function renderError(message) {
    const title = Ui.qs("#route-title");
    const sub = Ui.qs("#route-subtitle");
    if (title) title.textContent = "加载失败";
    if (sub) sub.textContent = message || "请返回重新生成";

    const summary = Ui.qs("#itinerary-summary");
    if (summary) {
      summary.innerHTML = `
        <div class="lg:col-span-12 rounded-2xl border border-border bg-card p-6 text-sm shadow-soft">
          <div class="font-heading text-base font-semibold">没有找到这个行程</div>
          <p class="mt-2 text-muted-foreground">链接可能已过期或不存在，请返回重新生成。</p>
          <div class="mt-4">
            <a class="btn btn-primary" href="/">返回首页</a>
          </div>
        </div>
      `;
    }

    const daysBox = Ui.qs("#itinerary-days");
    if (daysBox) daysBox.innerHTML = "";
  }

  async function main() {
    const itineraryId = window.__ITINERARY_ID__;
    if (!itineraryId) return;

    try {
      const itinerary = await fetchItinerary(itineraryId);
      renderItinerary(itinerary);
    } catch (err) {
      renderError(err && err.message ? err.message : "加载失败");
    }
  }

  document.addEventListener("DOMContentLoaded", main);
})();
