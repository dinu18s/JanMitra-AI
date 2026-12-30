/* JanMitra AI - Shared UI, Theme, Accessibility, Multilingual UI, API & Session Helpers */
(function () {
  const root = document.documentElement;

  const UI_STRINGS = {
    en: {
      heroTitle: "Government Services Made Simple with AI",
      heroSub: "Your voice, your language, your access to government services.",
      navHome: "Home",
      navAssistant: "AI Voice Assistant",
      navSchemes: "Explore Schemes",
      navEligibility: "Eligibility",
      navChecklist: "Checklist",
      navApply: "Apply Guide",
      navDashboard: "My Dashboard",
    },
    te: {
      heroTitle: "AI తో ప్రభుత్వ సేవలు మరింత సులభం",
      heroSub: "మీ గొంతు, మీ భాష, ప్రభుత్వ సేవలకు మీ సులభ మార్గం.",
      navHome: "హోమ్",
      navAssistant: "AI వాయిస్ సహాయకుడు",
      navSchemes: "పథకాలు చూడండి",
      navEligibility: "అర్హత మార్గదర్శనం",
      navChecklist: "పత్రాల జాబితా",
      navApply: "దరఖాస్తు విధానం",
      navDashboard: "నా డాష్‌బోర్డ్",
    },
    hi: {
      heroTitle: "AI के साथ सरकारी सेवाएं अब बेहद सरल",
      heroSub: "आपकी आवाज़, आपकी भाषा, सरकारी सेवाओं तक आपकी पहुंच।",
      navHome: "होम",
      navAssistant: "AI वॉयस असिस्टेंट",
      navSchemes: "योजनाएं खोजें",
      navEligibility: "पात्रता जांच",
      navChecklist: "दस्तावेज़ सूची",
      navApply: "आवेदन मार्गदर्शिका",
      navDashboard: "मेरा डैशबोर्ड",
    },
    ta: {
      heroTitle: "AI மூலம் அரசு சேவைகள் எளிமையாக்கப்படுகின்றன",
      heroSub: "உங்கள் குரல், உங்கள் மொழி, அரசு சேவைகளுக்கான எளிய வழி.",
      navHome: "முகப்பு",
      navAssistant: "AI குரல் உதவியாளர்",
      navSchemes: "திட்டங்கள்",
      navEligibility: "தகுதி வழிகாட்டி",
      navChecklist: "ஆவணப் பட்டியல்",
      navApply: "விண்ணப்ப வழிகாட்டி",
      navDashboard: "டாஷ்போர்டு",
    },
    kn: {
      heroTitle: "AI ಮೂಲಕ ಸರ್ಕಾರಿ ಸೇವೆಗಳು ಸುಲಭ",
      heroSub: "ನಿಮ್ಮ ಧ್ವನಿ, ನಿಮ್ಮ ಭಾಷೆ, ಸರ್ಕಾರಿ ಸೇವೆಗಳಿಗೆ ಸುಲಭ ಪ್ರವೇಶ.",
      navHome: "ಮುಖಪುಟ",
      navAssistant: "AI ಧ್ವನಿ ಸಹಾಯಕ",
      navSchemes: "ಯೋಜನೆಗಳು",
      navEligibility: "ಅರ್ಹತೆ",
      navChecklist: "ದಾಖಲೆ ಪಟ್ಟಿ",
      navApply: "ಅರ್ಜಿ ಮಾರ್ಗದರ್ಶಿ",
      navDashboard: "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
    },
    ml: {
      heroTitle: "AI ഉപയോഗിച്ച് സർക്കാർ സേവനങ്ങൾ ലളിതമാക്കാം",
      heroSub: "നിങ്ങളുടെ ശബ്ദം, നിങ്ങളുടെ ഭാഷ, സർക്കാർ സേവനങ്ങളിലേക്കുള്ള വഴി.",
      navHome: "ഹോം",
      navAssistant: "AI വോയ്സ് അസിസ്റ്റന്റ്",
      navSchemes: "പദ്ധതികൾ",
      navEligibility: "യോഗ്യത",
      navChecklist: "രേഖകൾ",
      navApply: "അപേക്ഷാ സഹായി",
      navDashboard: "ഡാഷ്‌ಬോർഡ്",
    },
    mr: {
      heroTitle: "AI मुळे शासकीय सेवा आता अधिक सोप्या",
      heroSub: "तुमचा आवाज, तुमची भाषा, शासकीय सेवांपर्यंत सोपा मार्ग.",
      navHome: "मुख्यपृष्ठ",
      navAssistant: "AI व्हॉइस सहाय्यक",
      navSchemes: "योजना पहा",
      navEligibility: "पात्रता तपासणी",
      navChecklist: "कागदपत्र यादी",
      navApply: "अर्ज मार्गदर्शन",
      navDashboard: "माझे डॅशबोर्ड",
    },
    bn: {
      heroTitle: "AI-এর মাধ্যমে সরকারি সেবা এখন আরও সহজ",
      heroSub: "আপনার কণ্ঠ, আপনার ভাষা, সরকারি সেবায় সহজ প্রবেশাধিকার।",
      navHome: "হোম",
      navAssistant: "AI ভয়েস অ্যাসিস্ট্যান্ট",
      navSchemes: "প্রকল্প দেখুন",
      navEligibility: "যোগ্যতা যাচাই",
      navChecklist: "নথিপত্র তালিকা",
      navApply: "আবেদন গাইড",
      navDashboard: "ড্যাশবোর্ড",
    },
  };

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

  function getGuestSessionToken() {
    let sid = localStorage.getItem("jm_guest_sid");
    if (!sid) {
      sid = "guest-" + Math.random().toString(36).slice(2) + Date.now().toString(36);
      localStorage.setItem("jm_guest_sid", sid);
    }
    return sid;
  }

  window.AFC = {
    getApiBase() {
      const configured = localStorage.getItem("jm_api_base") || window.JANMITRA_API_BASE || "";
      if (configured) return configured.replace(/\/+$/, "");
      return "";
    },

    setApiBase(url) {
      if (!url) {
        localStorage.removeItem("jm_api_base");
      } else {
        localStorage.setItem("jm_api_base", url.trim().replace(/\/+$/, ""));
      }
    },

    hasBackendConfigured() {
      if (!window.location.hostname.endsWith("github.io")) return true;
      return Boolean(this.getApiBase());
    },

    async api(url, opts = {}) {
      const base = this.getApiBase();
      if (window.location.hostname.endsWith("github.io") && !base && url.startsWith("/api/")) {
        throw new Error("Backend API URL is not configured for GitHub Pages. Connect your FastAPI server URL first.");
      }
      const fullUrl = url.startsWith("http") ? url : `${base}${url}`;
      const token = localStorage.getItem("jm_auth_token");
      const headers = Object.assign(
        {
          "Content-Type": "application/json",
          "X-Session-Token": getGuestSessionToken(),
        },
        token ? { Authorization: `Bearer ${token}` } : {},
        opts.headers || {}
      );
      if (opts.body instanceof FormData) {
        delete headers["Content-Type"];
      }
      const res = await fetch(fullUrl, Object.assign({}, opts, { headers, credentials: "include" }));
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

    applyUiTranslations(code) {
      const t = UI_STRINGS[code] || UI_STRINGS.en;
      document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.dataset.i18n;
        if (t[key]) el.textContent = t[key];
      });
    },

    setLang(code) {
      localStorage.setItem("afc_lang", code);
      document.cookie = `lang=${encodeURIComponent(code)}; path=/; max-age=2592000`;
      const sel = document.getElementById("globalLangSelect");
      if (sel) sel.value = code;
      this.applyUiTranslations(code);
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

    startVoiceNav() {
      if (!window.AFCVoice || !window.AFCVoice.isSTTSupported()) {
        this.showToast("Voice navigation requires Chrome or Edge Web Speech API.", true);
        return;
      }
      this.showToast("Listening for voice command (e.g. 'open schemes', 'open checklist', 'dark mode')...");
      window.AFCVoice.startListening({
        langCode: this.getLang(),
        onResult: ({ transcript, isFinal }) => {
          if (!isFinal) return;
          const cmd = transcript.toLowerCase();
          const navigate = (route, spaPage) => {
            if (typeof window.JMNav === "function") window.JMNav(spaPage);
            else window.location.href = route;
          };
          if (cmd.includes("home")) navigate("/", "home");
          else if (cmd.includes("assistant") || cmd.includes("chat")) navigate("/assistant", "assistant");
          else if (cmd.includes("scheme")) navigate("/schemes", "schemes");
          else if (cmd.includes("eligib")) navigate("/eligibility", "eligibility");
          else if (cmd.includes("check")) navigate("/checklist", "checklist");
          else if (cmd.includes("apply") || cmd.includes("guide")) navigate("/application-guidance", "apply");
          else if (cmd.includes("dash")) navigate("/dashboard", "dashboard");
          else if (cmd.includes("saved")) navigate("/saved", "saved");
          else if (cmd.includes("contact") || cmd.includes("help")) navigate("/contact", "contact");
          else if (cmd.includes("dark") || cmd.includes("light") || cmd.includes("theme")) this.toggleTheme();
          else this.showToast(`Command heard: "${transcript}". Say 'open schemes', 'open checklist', or 'open assistant'.`);
        },
        onError: (msg) => this.showToast(msg, true),
      });
    },

    showToast(msg, isError = false) {
      let box = document.getElementById("afcToast");
      if (!box) {
        box = document.createElement("div");
        box.id = "afcToast";
        box.style.cssText = "position:fixed;bottom:84px;right:22px;z-index:999;padding:12px 16px;border-radius:10px;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.22);max-width:360px;";
        document.body.appendChild(box);
      }
      box.style.background = isError ? "#E91E63" : "#087653";
      box.style.color = "#FFFFFF";
      box.textContent = msg;
      box.style.display = "block";
      clearTimeout(window._afcToastTimer);
      window._afcToastTimer = setTimeout(() => { box.style.display = "none"; }, 4200);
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
      window.AFC.applyUiTranslations(langSel.value || "en");
      langSel.addEventListener("change", (e) => window.AFC.setLang(e.target.value));
    }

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

    const accBtn = document.getElementById("accToggleBtn");
    const accPanel = document.getElementById("accPanel");
    if (accBtn && accPanel) {
      accBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        accPanel.classList.toggle("open");
      });
    }

    const mobBtn = document.getElementById("mobileMenuBtn");
    const navLinks = document.getElementById("mainNavLinks");
    if (mobBtn && navLinks) {
      mobBtn.addEventListener("click", () => navLinks.classList.toggle("mobile-open"));
    }

    if (!localStorage.getItem("afc_privacy_ack")) {
      const banner = document.getElementById("privacyConsentBanner");
      if (banner) banner.style.display = "block";
    }
  });
})();
