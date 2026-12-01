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

  function renderWarnings(warnings) {
    const box = Ui.qs("#warnings");
    if (!box) return;
    if (!Array.isArray(warnings) || warnings.length === 0) {
      box.classList.add("hidden");
      return;
    }

    box.classList.remove("hidden");
    box.innerHTML = `
      <div class="flex items-start gap-3">
        <div class="mt-0.5 inline-flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-muted">
          <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 9v4" />
            <path d="M12 17h.01" />
            <path d="M10.3 3.6h3.4l8.3 14.4-1.7 3H3.7L2 18l8.3-14.4Z" />
          </svg>
        </div>
        <div class="flex-1">
          <div class="font-heading text-sm font-semibold">提示</div>
          <ul class="mt-1 list-disc space-y-1 pl-5 text-sm text-muted-foreground">
            ${warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("")}
          </ul>
        </div>
      </div>
    `;
  }

  function escapeHtml(str) {
    return String(str || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function optionBadgeClasses(label) {
    if (label === "cheap") return "border border-border bg-muted text-foreground";
    if (label === "fast") return "border border-border bg-background text-foreground";
    if (label === "comfy") return "border border-border bg-background text-foreground";
    if (label === "smart") return "border border-primary/40 bg-primary/10 text-foreground";
    return "border border-border bg-muted text-foreground";
  }

  function renderOptionCard(opt) {
    const t = opt.transport || {};
    const h = opt.lodging || {};
    const m = opt.metrics || {};
    const links = Array.isArray(opt.booking_links) ? opt.booking_links.slice(0, 2) : [];
    const isPrimary = opt.label === "smart";

    return `
      <article class="relative overflow-hidden rounded-2xl border border-border bg-card p-5 shadow-soft">
        <div class="flex items-start justify-between gap-3">
          <div>
            <div class="inline-flex items-center gap-2">
              <span class="inline-flex items-center rounded-full px-2 py-1 text-xs font-semibold ${optionBadgeClasses(opt.label)}">
                ${labelText(opt.label)}
              </span>
              ${isPrimary ? `<span class="text-xs font-semibold text-muted-foreground">推荐</span>` : ""}
            </div>
            <h3 class="mt-3 font-heading text-lg font-semibold tracking-tight">${escapeHtml(opt.title || labelText(opt.label))}</h3>
          </div>
          <div class="text-right">
            <div class="text-xs text-muted-foreground">总价</div>
            <div class="mt-1 font-heading text-2xl font-semibold tracking-tight">${Ui.formatCNY(opt.total_price)}</div>
            <div class="mt-1 text-xs text-muted-foreground">人均 ${Ui.formatCNY(opt.price_per_person)}</div>
          </div>
        </div>

        <div class="mt-4 grid gap-3 rounded-xl border border-border bg-muted p-4">
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">交通</span>
            <span class="font-semibold">${modeText(t.mode)} · ${escapeHtml(m.depart_time)} → ${escapeHtml(m.arrive_time)}</span>
          </div>
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">耗时</span>
            <span class="font-semibold">${Ui.formatDuration(m.duration_hours)}</span>
          </div>
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">换乘</span>
            <span class="font-semibold">${Number(t.transfers || 0)} 次</span>
          </div>
          ${
            t.return_leg
              ? `
                <div class="flex items-center justify-between text-sm">
                  <span class="text-muted-foreground">返程</span>
                  <span class="font-semibold">${modeText(t.return_leg.mode)} · ${escapeHtml(t.return_leg.depart_time)} → ${escapeHtml(t.return_leg.arrive_time)}</span>
                </div>
              `
              : ""
          }
          <div class="flex items-center justify-between text-sm">
            <span class="text-muted-foreground">住宿</span>
            <span class="font-semibold">¥${Number(h.price_per_night || 0)} /晚/间</span>
          </div>
        </div>

        <div class="mt-4">
          <div class="text-xs font-semibold text-muted-foreground">费用拆分</div>
          <div class="mt-2 grid gap-2 text-sm">
            <div class="flex items-center justify-between">
              <span class="text-muted-foreground">交通</span>
              <span class="font-semibold">${Ui.formatCNY(opt.breakdown && opt.breakdown.transport)}</span>
            </div>
            <div class="flex items-center justify-between">
              <span class="text-muted-foreground">住宿</span>
              <span class="font-semibold">${Ui.formatCNY(opt.breakdown && opt.breakdown.lodging)}</span>
            </div>
          </div>
        </div>

        <div class="mt-4">
          <div class="text-xs font-semibold text-muted-foreground">为什么</div>
          <ul class="mt-2 list-disc space-y-1 pl-5 text-sm text-muted-foreground">
            ${(opt.explanation || []).slice(0, 5).map((x) => `<li>${escapeHtml(x)}</li>`).join("")}
          </ul>
        </div>

        <div class="mt-5 flex flex-wrap gap-2">
          <button
            type="button"
            class="btn btn-secondary"
            data-action="create-itinerary"
            data-option-label="${escapeHtml(opt.label)}"
            data-export-hide
          >
            <span class="btn-label">生成行程</span>
            <span class="btn-spinner hidden" aria-hidden="true"></span>
          </button>
          ${links
            .map(
              (l, idx) => `
                <a
                  class="btn ${idx === 0 && isPrimary ? "btn-primary" : "btn-secondary"}"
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
      </article>
    `;
  }

  function renderCompareRows(options) {
    const tbody = Ui.qs("#compare-body");
    if (!tbody) return;
    tbody.innerHTML = options
      .map((opt) => {
        const t = opt.transport || {};
        const h = opt.lodging || {};
        const m = opt.metrics || {};
        return `
          <tr class="border-b border-border">
            <td class="py-4 pr-4 font-semibold">${labelText(opt.label)}</td>
            <td class="py-4 pr-4 font-semibold">${Ui.formatCNY(opt.total_price)}</td>
            <td class="py-4 pr-4">${modeText(t.mode)} ${escapeHtml(m.depart_time)}→${escapeHtml(m.arrive_time)}</td>
            <td class="py-4 pr-4">${Ui.formatDuration(m.duration_hours)}</td>
            <td class="py-4 pr-4">${Number(t.transfers || 0)}</td>
            <td class="py-4 pr-4">${escapeHtml(h.name || "—")}</td>
            <td class="py-4 pr-4">${h.distance_km != null ? `${h.distance_km}km` : "—"}</td>
            <td class="py-4 pr-4">${h.rating != null ? h.rating : "—"}</td>
          </tr>
        `;
      })
      .join("");
  }

  function updateHeader(summary) {
    const title = Ui.qs("#route-title");
    const sub = Ui.qs("#route-subtitle");
    title.textContent = summary && summary.route ? summary.route : "方案结果";
    const parts = [];
    if (summary && summary.depart_date) parts.push(`出发：${summary.depart_date}`);
    if (summary && typeof summary.nights === "number") parts.push(`住宿：${summary.nights} 晚`);
    if (summary && summary.trip_type === "round_trip") parts.push("往返");
    if (summary && typeof summary.travelers === "number") parts.push(`人数：${summary.travelers}`);
    if (summary && summary.budget_cap) parts.push(`预算：¥${Number(summary.budget_cap).toLocaleString("zh-CN")}`);
    if (summary && Array.isArray(summary.interests) && summary.interests.length) parts.push(`兴趣：${summary.interests.join(" / ")}`);
    sub.textContent = parts.length ? parts.join(" · ") : "已生成方案";
  }

  async function fetchPlan(planId) {
    const res = await fetch(`/api/plans/${encodeURIComponent(planId)}`);
    const data = await res.json().catch(() => null);
    if (!res.ok) throw new Error((data && data.error) || "加载失败");
    return data;
  }

  async function createItinerary(planId, optionLabel) {
    const res = await fetch("/api/itineraries", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plan_id: planId, option_label: optionLabel }),
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) throw new Error((data && data.error) || "生成失败");
    return data;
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

  async function exportPlanPdf(plan) {
    const btn = Ui.qs("#export-pdf");
    setAsyncButton(btn, true, "生成中…");

    try {
      if (!window.html2canvas) throw new Error("导出组件未加载（请检查网络）");
      if (!window.jspdf || !window.jspdf.jsPDF) throw new Error("导出组件未加载（请检查网络）");

      const target = Ui.qs("#plan-root") || Ui.qs("main") || document.body;

      const canvas = await window.html2canvas(target, {
        backgroundColor: "#ffffff",
        scale: 2,
        useCORS: true,
        logging: false,
        onclone: (doc) => {
          doc.querySelectorAll("[data-export-hide]").forEach((el) => {
            el.style.display = "none";
          });
        },
      });

      const imgData = canvas.toDataURL("image/jpeg", 0.92);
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

      const s = (plan && plan.summary) || {};
      const filename = sanitizeFileName(`${s.origin || ""}-${s.destination || ""}_${s.depart_date || ""}_出行方案.pdf`) || "出行方案.pdf";
      pdf.save(filename);
    } finally {
      setAsyncButton(btn, false);
    }
  }

  function bindActions(plan) {
    const copyLink = Ui.qs("#copy-link");
    const copySummary = Ui.qs("#copy-summary");
    const exportPdf = Ui.qs("#export-pdf");

    Ui.qsa('[data-action="create-itinerary"]').forEach((btn) => {
      btn.addEventListener("click", async () => {
        const optionLabel = String(btn.dataset.optionLabel || "cheap");
        try {
          setAsyncButton(btn, true, "生成中…");
          const itn = await createItinerary(plan.plan_id || window.__PLAN_ID__, optionLabel);
          if (itn && itn.itinerary_id) window.location.href = `/itinerary/${encodeURIComponent(itn.itinerary_id)}`;
        } catch (err) {
          console.error(err);
          setAsyncButton(btn, false);
          const label = btn.querySelector(".btn-label") || btn;
          label.textContent = "生成失败";
          setTimeout(() => {
            if (btn.dataset.defaultLabel) label.textContent = btn.dataset.defaultLabel;
          }, 1200);
        }
      });
    });

    if (exportPdf) {
      exportPdf.addEventListener("click", async () => {
        try {
          await exportPlanPdf(plan);
        } catch {
          // handled inside exportPlanPdf
        }
      });
    }
    if (copyLink) {
      copyLink.addEventListener("click", async () => {
        const ok = await Ui.copyText(window.location.href);
        copyLink.textContent = ok ? "已复制" : "复制失败";
        setTimeout(() => (copyLink.textContent = "复制分享链接"), 1200);
      });
    }
    if (copySummary) {
      copySummary.addEventListener("click", async () => {
        const cheap = Array.isArray(plan.options) ? plan.options.find((o) => o.label === "cheap") : null;
        if (!cheap) return;
        const sum = `${plan.summary.route}（${plan.summary.depart_date}）\n最省钱：${Ui.formatCNY(cheap.total_price)}（人均 ${Ui.formatCNY(
          cheap.price_per_person
        )}）\n交通：${modeText(cheap.transport.mode)} ${cheap.metrics.depart_time}→${cheap.metrics.arrive_time}\n住宿：${
          cheap.lodging.name
        }（${plan.summary.nights}晚）`;
        const ok = await Ui.copyText(sum);
        copySummary.textContent = ok ? "已复制" : "复制失败";
        setTimeout(() => (copySummary.textContent = "复制最省钱摘要"), 1200);
      });
    }
  }

  async function main() {
    const planId = window.__PLAN_ID__;
    if (!planId) return;

    try {
      const plan = await fetchPlan(planId);
      updateHeader(plan.summary);
      renderWarnings(plan.warnings);

      const container = Ui.qs("#options");
      container.innerHTML = (plan.options || []).map(renderOptionCard).join("");
      renderCompareRows(plan.options || []);
      bindActions(plan);
    } catch (err) {
      const title = Ui.qs("#route-title");
      const sub = Ui.qs("#route-subtitle");
      title.textContent = "加载失败";
      sub.textContent = err && err.message ? err.message : "请返回重新生成";

      const container = Ui.qs("#options");
      container.innerHTML = `
        <div class="rounded-2xl border border-border bg-card p-6 text-sm">
          <div class="font-heading text-base font-semibold">没有找到这个 plan_id</div>
          <p class="mt-2 text-muted-foreground">链接可能已过期或不存在，请返回重新生成。</p>
          <div class="mt-4">
            <a class="btn btn-primary" href="/">返回首页</a>
          </div>
        </div>
      `;
      renderCompareRows([]);
    }
  }

  document.addEventListener("DOMContentLoaded", main);
})();
