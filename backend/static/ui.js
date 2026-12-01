(function () {
  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }

  function qsa(sel, root) {
    return Array.from((root || document).querySelectorAll(sel));
  }

  function formatCNY(amount) {
    const n = Number(amount);
    if (!Number.isFinite(n)) return "—";
    return `¥${Math.round(n).toLocaleString("zh-CN")}`;
  }

  function formatDuration(hours) {
    const h = Number(hours);
    if (!Number.isFinite(h)) return "—";
    const totalMin = Math.max(0, Math.round(h * 60));
    const hh = Math.floor(totalMin / 60);
    const mm = totalMin % 60;
    if (hh <= 0) return `${mm}分`;
    if (mm === 0) return `${hh}小时`;
    return `${hh}小时${mm}分`;
  }

  async function copyText(text) {
    const value = String(text || "");
    try {
      await navigator.clipboard.writeText(value);
      return true;
    } catch {
      try {
        const ta = document.createElement("textarea");
        ta.value = value;
        ta.style.position = "fixed";
        ta.style.left = "-9999px";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
        return true;
      } catch {
        return false;
      }
    }
  }

  function setButtonLoading(btn, loading) {
    const label = btn.querySelector(".btn-label");
    const spinner = btn.querySelector(".btn-spinner");
    if (!label || !spinner) return;
    if (loading) {
      btn.disabled = true;
      spinner.classList.remove("hidden");
      label.textContent = "生成中…";
    } else {
      btn.disabled = false;
      spinner.classList.add("hidden");
      label.textContent = "生成最省钱方案";
    }
  }

  window.Ui = {
    qs,
    qsa,
    formatCNY,
    formatDuration,
    copyText,
    setButtonLoading,
  };
})();

