/* AI for Citizen - Shared UI, Theme, Accessibility, Language & API Helpers */
(function () {
  const root = document.documentElement;

  function applyPrefs() {
    const theme = localStorage.getItem("afc_theme") || "light";
    const contrast = localStorage.getItem("afc_contrast") || "normal";
    const textSize = localStorage.getItem("afc_text_size") || "normal";
    const simpleMode = localStorage.getItem("afc_simple_mode") || "false";
    root.setAttribute("data-theme", theme);
    root.setAttribute("data-contrast", contrast);
    root.setAttribute("data-text-size", textSize);
    root.setAttribute("data-simple-mode", simpleMode);
  }
  applyPrefs();

  window.AFC = {
    async api(url, opts = {}) {
      const headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
      if (opts.body instanceof FormData) {
        delete headers["Content-Type"];
      }
      const res = await fetch(url, Object.assign({}, opts, { headers, credentials: "same-origin" }));
      const ct = res.headers.get("content-type") || "";
      const data = ct.includes("application/json") ? await res.json() : await res.text();
      if (!res.ok) {
        const msg = (data && data.detail) ? data.detail : `Request failed (${res.status})`;
        throw new Error(msg);
      }
      return data;
    },

    getLang() {
      return localStorage.getItem("afc_lang") || document.getElementById("globalLangSelect")?.value || "en";
    },

    setLang(code) {
      localStorage.setItem("afc_lang", code);
      document.cookie = `lang=${encodeURIComponent(code)}; path=/; max-age=2592000`;
      const sel = document.getElementById("globalLangSelect");
      if (sel) sel.value = code;
      window.dispatchEvent(new CustomEvent("afc:lang-changed", { detail: { lang: code } }));
    },

    toggleTheme() {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      localStorage.setItem("afc_theme", next);
      applyPrefs();
    },

    toggleContrast() {
      const next = root.getAttribute("data-contrast") === "high" ? "normal" : "high";
      localStorage.setItem("afc_contrast", next);
      applyPrefs();
    },

    toggleTextSize() {
      const next = root.getAttribute("data-text-size") === "large" ? "normal" : "large";
      localStorage.setItem("afc_text_size", next);
      applyPrefs();
    },

    toggleSimpleMode() {
      const next = root.getAttribute("data-simple-mode") === "true" ? "false" : "true";
      localStorage.setItem("afc_simple_mode", next);
      applyPrefs();
    },

    showToast(msg, isError = false) {
      let box = document.getElementById("afcToast");
      if (!box) {
        box = document.createElement("div");
        box.id = "afcToast";
        box.style.cssText = "position:fixed;bottom:84px;right:22px;z-index:999;padding:12px 16px;border-radius:10px;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.22);max-width:340px;";
        document.body.appendChild(box);
      }
      box.style.background = isError ? "#E91E63" : "#087653";
      box.style.color = "#FFFFFF";
      box.textContent = msg;
      box.style.display = "block";
      clearTimeout(window._afcToastTimer);
      window._afcToastTimer = setTimeout(() => { box.style.display = "none"; }, 3800);
    },

    escapeHtml(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    },

    formatMarkdownLite(text) {
      let safe = this.escapeHtml(text);
      safe = safe.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
      safe = safe.replace(/_(.+?)_/g, "<em>$1</em>");
      safe = safe.replace(/\n/g, "<br>");
      return safe;
    },
  };

  document.addEventListener("DOMContentLoaded", () => {
    const langSel = document.getElementById("globalLangSelect");
    const savedLang = localStorage.getItem("afc_lang");
    if (langSel) {
      if (savedLang) langSel.value = savedLang;
      langSel.addEventListener("change", (e) => window.AFC.setLang(e.target.value));
    }

    // Dropdown toggles
    document.querySelectorAll("[data-dropdown-btn]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const wrap = btn.closest(".dropdown");
        const wasOpen = wrap.classList.contains("open");
        document.querySelectorAll(".dropdown.open").forEach((d) => d.classList.remove("open"));
        if (!wasOpen) wrap.classList.add("open");
      });
    });
    document.addEventListener("click", () => {
      document.querySelectorAll(".dropdown.open").forEach((d) => d.classList.remove("open"));
    });

    // Accessibility panel toggle
    const accBtn = document.getElementById("accToggleBtn");
    const accPanel = document.getElementById("accPanel");
    if (accBtn && accPanel) {
      accBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        accPanel.classList.toggle("open");
      });
    }

    // Mobile nav toggle
    const mobBtn = document.getElementById("mobileMenuBtn");
    const navLinks = document.getElementById("mainNavLinks");
    if (mobBtn && navLinks) {
      mobBtn.addEventListener("click", () => navLinks.classList.toggle("mobile-open"));
    }

    // Consent banner for guest / unconsented session
    if (!localStorage.getItem("afc_privacy_ack")) {
      const banner = document.getElementById("privacyConsentBanner");
      if (banner) banner.style.display = "block";
    }
  });
})();
