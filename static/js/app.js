/* JanMitra AI - Shared UI, Theme, Accessibility, Multilingual UI, API & Session Helpers */
(function () {
  const root = document.documentElement;

  const UI_STRINGS = {
    en: {
      tagline: "JanMitra AI is a multilingual, voice-enabled platform that helps citizens discover government schemes, understand eligibility, and find required documents easily.",
      heroTitle: "Find the Right Government Schemes in Seconds",
      heroSub: "JanMitra AI is a multilingual, voice-enabled platform that helps citizens discover government schemes, understand eligibility, and find required documents easily.",
      searchPlaceholder: "Ask about a scheme, e.g., housing loan, scholarship, farmer subsidy...",
      searchBtn: "Find Schemes",
      listeningPrompt: "Listening... Speak clearly in English",
      chipFarmers: "Schemes for Farmers",
      chipStudents: "Student Scholarships",
      chipWomen: "Women Entrepreneurs",
      chipHealth: "Health Insurance",
      popularTitle: "Popular Government Schemes",
      navHome: "Home",
      navAssistant: "AI Voice Assistant",
      navSchemes: "Explore Schemes",
      navEligibility: "Eligibility",
      navChecklist: "Checklist",
      navApply: "Apply Guide",
      navDashboard: "My Dashboard",
      footerNote: "JanMitra AI is a multilingual, voice-enabled platform that helps citizens discover government schemes, understand eligibility, and find required documents easily.",
    },
    hi: {
      tagline: "सरकारी योजनाओं, पात्रता और दस्तावेज़ों के लिए आपकी आवाज़-आधारित मार्गदर्शिका।",
      heroTitle: "कुछ ही सेकंड में सही सरकारी योजनाएं खोजें",
      heroSub: "सरकारी योजनाओं, पात्रता और दस्तावेज़ों के लिए आपकी आवाज़-आधारित मार्गदर्शिका।",
      searchPlaceholder: "योजना पूछें, जैसे: छात्रवृत्ति, किसान सहायता, आवास योजना...",
      searchBtn: "खोजें",
      listeningPrompt: "सुन रहा हूँ... हिन्दी में बोलें",
      chipFarmers: "किसान योजनाएं",
      chipStudents: "छात्रवृत्तियां",
      chipWomen: "महिला उद्यमी",
      chipHealth: "स्वास्थ्य बीमा",
      popularTitle: "लोकप्रिय सरकारी योजनाएं",
      navHome: "होम",
      navAssistant: "AI वॉयस असिस्टेंट",
      navSchemes: "योजनाएं खोजें",
      navEligibility: "पात्रता जांच",
      navChecklist: "दस्तावेज़ सूची",
      navApply: "आवेदन मार्गदर्शिका",
      navDashboard: "मेरा डैशबोर्ड",
      footerNote: "JanMitra AI — सरकारी योजनाओं, पात्रता और दस्तावेज़ों के लिए आपकी आवाज़-आधारित मार्गदर्शिका।",
    },
    te: {
      tagline: "ప్రభుత్వ పథకాలు, అర్హత మరియు పత్రాల కోసం మీ వాయిస్ మార్గదర్శి.",
      heroTitle: "సెకన్లలో సరైన ప్రభుత్వ పథకాలను కనుగొనండి",
      heroSub: "ప్రభుత్వ పథకాలు, అర్హత మరియు పత్రాల కోసం మీ వాయిస్ మార్గదర్శి.",
      searchPlaceholder: "పథకం గురించి అడగండి, ఉదా: స్కాలర్‌షిప్, రైతు సహాయం, గృహ రుణం...",
      searchBtn: "వెతకండి",
      listeningPrompt: "వింటున్నాను... తెలుగులో మాట్లాడండి",
      chipFarmers: "రైతు పథకాలు",
      chipStudents: "విద్యార్థి స్కాలర్‌షిప్‌లు",
      chipWomen: "మహిళా పారిశ్రామికవేత్తలు",
      chipHealth: "ఆరోగ్య బీమా",
      popularTitle: "ప్రజాదరణ పొందిన ప్రభుత్వ పథకాలు",
      navHome: "హోమ్",
      navAssistant: "AI వాయిస్ సహాయకుడు",
      navSchemes: "పథకాలు చూడండి",
      navEligibility: "అర్హత మార్గదర్శనం",
      navChecklist: "పత్రాల జాబితా",
      navApply: "దరఖాస్తు విధానం",
      navDashboard: "నా డాష్‌బోర్డ్",
      footerNote: "JanMitra AI — ప్రభుత్వ పథకాలు, అర్హత మరియు పత్రాల కోసం మీ వాయిస్ మార్గదర్శి.",
    },
    ta: {
      tagline: "அரசு திட்டங்கள், தகுதி மற்றும் ஆவணங்களுக்கான உங்கள் குரல் வழிகாட்டி.",
      heroTitle: "சில நொடிகளில் சரியான அரசு திட்டங்களைக் கண்டறியுங்கள்",
      heroSub: "அரசு திட்டங்கள், தகுதி மற்றும் ஆவணங்களுக்கான உங்கள் குரல் வழிகாட்டி.",
      searchPlaceholder: "திட்டத்தைப் பற்றி கேளுங்கள், எ.கா: உதவித்தொகை, விவசாயி உதவி, வீட்டு கடன்...",
      searchBtn: "தேடு",
      listeningPrompt: "கேட்கிறேன்... தமிழில் பேசுங்கள்",
      chipFarmers: "விவசாயி திட்டங்கள்",
      chipStudents: "மாணவர் உதவித்தொகை",
      chipWomen: "பெண் தொழில்முனைவோர்",
      chipHealth: "மருத்துவ காப்பீடு",
      popularTitle: "பிரபலமான அரசு திட்டங்கள்",
      navHome: "முகப்பு",
      navAssistant: "AI குரல் உதவியாளர்",
      navSchemes: "திட்டங்கள்",
      navEligibility: "தகுதி வழிகாட்டி",
      navChecklist: "ஆவணப் பட்டியல்",
      navApply: "விண்ணப்ப வழிகாட்டி",
      navDashboard: "டாஷ்போர்டு",
      footerNote: "JanMitra AI — அரசு திட்டங்கள், தகுதி மற்றும் ஆவணங்களுக்கான உங்கள் குரல் வழிகாட்டி.",
    },
    bn: {
      tagline: "সরকারি প্রকল্প, যোগ্যতা ও নথিপত্রের জন্য আপনার ভয়েস-চালিত গাইড।",
      heroTitle: "কয়েক সেকেন্ডে সঠিক সরকারি প্রকল্প খুঁজে পান",
      heroSub: "সরকারি প্রকল্প, যোগ্যতা ও নথিপত্রের জন্য আপনার ভয়েস-চালিত গাইড।",
      searchPlaceholder: "প্রকল্প সম্পর্কে জিজ্ঞাসা করুন, যেমন: বৃত্তি, কৃষক সহায়তা, গৃহঋণ...",
      searchBtn: "খুঁজুন",
      listeningPrompt: "শুনছি... বাংলায় বলুন",
      chipFarmers: "কৃষক প্রকল্প",
      chipStudents: "ছাত্র বৃত্তি",
      chipWomen: "নারী উদ্যোক্তা",
      chipHealth: "স্বাস্থ্য বীমা",
      popularTitle: "জনপ্রিয় সরকারি প্রকল্প",
      navHome: "হোম",
      navAssistant: "AI ভয়েস অ্যাসিস্ট্যান্ট",
      navSchemes: "প্রকল্প দেখুন",
      navEligibility: "যোগ্যতা যাচাই",
      navChecklist: "নথিপত্র তালিকা",
      navApply: "আবেদন গাইড",
      navDashboard: "ড্যাশবোর্ড",
      footerNote: "JanMitra AI — সরকারি প্রকল্প, যোগ্যতা ও নথিপত্রের জন্য আপনার ভয়েস-চালিত গাইড।",
    },
    mr: {
      tagline: "शासकीय योजना, पात्रता आणि कागदपत्रांसाठी तुमचा आवाज-आधारित मार्गदर्शक.",
      heroTitle: "काही सेकंदांत योग्य शासकीय योजना शोधा",
      heroSub: "शासकीय योजना, पात्रता आणि कागदपत्रांसाठी तुमचा आवाज-आधारित मार्गदर्शक.",
      searchPlaceholder: "योजनेबद्दल विचारा, उदा: शिष्यवृत्ती, शेतकरी मदत, घरकुल...",
      searchBtn: "शोधा",
      listeningPrompt: "ऐकत आहे... मराठीत बोला",
      chipFarmers: "शेतकरी योजना",
      chipStudents: "विद्यार्थी शिष्यवृत्ती",
      chipWomen: "महिला उद्योजक",
      chipHealth: "आरोग्य विमा",
      popularTitle: "लोकप्रिय शासकीय योजना",
      navHome: "मुख्यपृष्ठ",
      navAssistant: "AI व्हॉइस सहाय्यक",
      navSchemes: "योजना पहा",
      navEligibility: "पात्रता तपासणी",
      navChecklist: "कागदपत्र यादी",
      navApply: "अर्ज मार्गदर्शन",
      navDashboard: "माझे डॅशबोर्ड",
      footerNote: "JanMitra AI — शासकीय योजना, पात्रता आणि कागदपत्रांसाठी तुमचा आवाज-आधारित मार्गदर्शक.",
    },
    kn: {
      tagline: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು, ಅರ್ಹತೆ ಮತ್ತು ದಾಖಲೆಗಳಿಗಾಗಿ ನಿಮ್ಮ ಧ್ವನಿ ಮಾರ್ಗದರ್ಶಿ.",
      heroTitle: "ಕೆಲವೇ ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಸೂಕ್ತ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ",
      heroSub: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು, ಅರ್ಹತೆ ಮತ್ತು ದಾಖಲೆಗಳಿಗಾಗಿ ನಿಮ್ಮ ಧ್ವನಿ ಮಾರ್ಗದರ್ಶಿ.",
      searchPlaceholder: "ಯೋಜನೆಯ ಬಗ್ಗೆ ಕೇಳಿ, ಉದಾ: ವಿದ್ಯಾರ್ಥಿವೇತನ, ರೈತ ಸಹಾಯ...",
      searchBtn: "ಹುಡುಕಿ",
      listeningPrompt: "ಆಲಿಸುತ್ತಿದ್ದೇನೆ... ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡಿ",
      chipFarmers: "ರೈತ ಯೋಜನೆಗಳು",
      chipStudents: "ವಿದ್ಯಾರ್ಥಿವೇತನ",
      chipWomen: "ಮಹಿಳಾ ಉದ್ಯಮಿಗಳು",
      chipHealth: "ಆರೋಗ್ಯ ವಿಮೆ",
      popularTitle: "ಜನಪ್ರಿಯ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
      navHome: "ಮುಖಪುಟ",
      navAssistant: "AI ಧ್ವನಿ ಸಹಾಯಕ",
      navSchemes: "ಯೋಜನೆಗಳು",
      navEligibility: "ಅರ್ಹತೆ",
      navChecklist: "ದಾಖಲೆ ಪಟ್ಟಿ",
      navApply: "ಅರ್ಜಿ ಮಾರ್ಗದರ್ಶಿ",
      navDashboard: "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
      footerNote: "JanMitra AI — ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು, ಅರ್ಹತೆ ಮತ್ತು ದಾಖಲೆಗಳಿಗಾಗಿ ನಿಮ್ಮ ಧ್ವನಿ ಮಾರ್ಗದರ್ಶಿ.",
    },
    ml: {
      tagline: "സർക്കാർ പദ്ധതികൾ, യോഗ്യത, രേഖകൾ എന്നിവയ്ക്കുള്ള നിങ്ങളുടെ ശബ്ദ മാർഗ്ഗനിർദ്ദേശി.",
      heroTitle: "സെക്കൻഡുകൾക്കുള്ളിൽ അനുയോജ്യമായ സർക്കാർ പദ്ധതികൾ കണ്ടെത്തൂ",
      heroSub: "സർക്കാർ പദ്ധതികൾ, യോഗ്യത, രേഖകൾ എന്നിവയ്ക്കുള്ള നിങ്ങളുടെ ശബ്ദ മാർഗ്ഗനിർദ്ദേശി.",
      searchPlaceholder: "പദ്ധതിയെക്കുറിച്ച് ചോദിക്കുക, ഉദാ: സ്കോളർഷിപ്പ്, കർഷക സഹായം...",
      searchBtn: "തിരയുക",
      listeningPrompt: "കേൾക്കുന്നു... മലയാളത്തിൽ സംസാരിക്കുക",
      chipFarmers: "കർഷക പദ്ധതികൾ",
      chipStudents: "വിദ്യാർത്ഥി സ്കോളർഷിപ്പുകൾ",
      chipWomen: "വനിതാ സംരംഭകർ",
      chipHealth: "ആരോഗ്യ ഇൻഷുറൻസ്",
      popularTitle: "ജനപ്രിയ സർക്കാർ പദ്ധതികൾ",
      navHome: "ഹോം",
      navAssistant: "AI വോയ്സ് അസിസ്റ്റന്റ്",
      navSchemes: "പദ്ധതികൾ",
      navEligibility: "യോഗ്യത",
      navChecklist: "രേഖകൾ",
      navApply: "അപേക്ഷാ സഹായി",
      navDashboard: "ഡാഷ്‌ಬോർഡ്",
      footerNote: "JanMitra AI — സർക്കാർ പദ്ധതികൾ, യോഗ്യത, രേഖകൾ എന്നിവയ്ക്കുള്ള നിങ്ങളുടെ ശബ്ദ മാർഗ്ഗനിർദ്ദേശി.",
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
    getString(key) {
      const lang = this.getLang();
      return (UI_STRINGS[lang] || UI_STRINGS.en)[key] || UI_STRINGS.en[key] || "";
    },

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
      document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        const key = el.dataset.i18nPlaceholder;
        if (t[key]) el.setAttribute("placeholder", t[key]);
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
      this.showToast(this.getString("listeningPrompt"));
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
