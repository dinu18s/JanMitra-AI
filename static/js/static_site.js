/* JanMitra AI - Frontend Controller (Backend-Connected with Honest Static Fallback) */
(function () {
  const LANGUAGES = [
    { code: "en", name: "English", native: "English", locale: "en-IN" },
    { code: "te", name: "Telugu", native: "తెలుగు", locale: "te-IN" },
    { code: "hi", name: "Hindi", native: "हिन्दी", locale: "hi-IN" },
    { code: "ta", name: "Tamil", native: "தமிழ்", locale: "ta-IN" },
    { code: "kn", name: "Kannada", native: "ಕನ್ನಡ", locale: "kn-IN" },
    { code: "ml", name: "Malayalam", native: "മലയാളം", locale: "ml-IN" },
    { code: "mr", name: "Marathi", native: "मराठी", locale: "mr-IN" },
    { code: "bn", name: "Bengali", native: "বাংলা", locale: "bn-IN" },
  ];

  // Static fallback catalog used ONLY when no FastAPI backend URL is configured on GitHub Pages
  const FALLBACK_SCHEMES = [
    {
      id: 1,
      code: "SCH-EDU-001",
      title: "Post-Matric Scholarship for Higher & Technical Education",
      category: "Student Scholarships",
      categorySlug: "student-scholarships",
      state: "All India (State-implemented via NSP)",
      audience: "Students (Undergraduate / B.Tech / Diploma / PG)",
      description: "Reference profile for central & state-linked Post-Matric Scholarships supporting B.Tech, college, polytechnic, and postgraduate students.",
      benefits: "Tuition fee reimbursement and annual academic/maintenance allowance (verify exact state/central rules on scholarships.gov.in).",
      url: "https://scholarships.gov.in/",
      source: "National Scholarship Portal (NSP) Reference Guidelines",
      verifiedDate: "2026-11-15",
      keywords: "scholarship btech engineering degree college student tuition vidyarthi chaduvutunna",
      criteria: [
        { field: "student_status", label: "Student Enrollment", expected: ["enrolled"], prompt: "Are you currently enrolled in a recognized college/school?", options: ["enrolled", "not_enrolled"] },
        { field: "education_level", label: "Education Level", expected: ["intermediate", "diploma", "btech", "undergraduate", "postgraduate"], prompt: "What is your current education level?", options: ["intermediate", "diploma", "btech", "undergraduate", "postgraduate"] },
        { field: "state", label: "State / UT", expected: ["all"], prompt: "Which state are you studying in?", options: ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Other"] },
        { field: "income_category", label: "Annual Family Income", expected: ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l"], prompt: "What is your annual family income bracket?", options: ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l", "above_5l"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "Identity & DBT authentication", tip: "Ensure mobile is linked for OTP." },
        { name: "Income Certificate", mandatory: true, why: "Confirms household income within limits", tip: "Must be valid for current financial year." },
        { name: "Study / Bonafide Certificate", mandatory: true, why: "Proves active course enrollment (e.g. B.Tech)", tip: "Obtain on college letterhead." },
        { name: "Previous Year Marksheet", mandatory: true, why: "Confirms academic progression", tip: "Keep PDF scan ready." },
        { name: "Bank Passbook (Aadhaar-seeded)", mandatory: true, why: "Direct Benefit Transfer (DBT) credit", tip: "Confirm NPCI mapping with bank." }
      ],
      procedure: "1. Register on National Scholarship Portal (NSP) or state portal.\n2. Complete OTR with Aadhaar e-KYC.\n3. Enter college & income details.\n4. Upload documents and submit before cycle deadline."
    },
    {
      id: 2,
      code: "SCH-FRM-001",
      title: "PM-KISAN Samman Nidhi (Farmer Income Support)",
      category: "Farmer Welfare",
      categorySlug: "farmer-welfare",
      state: "All India",
      audience: "Small & Marginal Landholding Farmers",
      description: "Reference profile for income support to eligible cultivable landholding farmer families.",
      benefits: "Direct periodic financial installments transferred to Aadhaar-linked bank accounts.",
      url: "https://pmkisan.gov.in/",
      source: "PM-KISAN Operational Guidelines Reference",
      verifiedDate: "2026-12-01",
      keywords: "farmer kisan rythu agriculture land crop income support",
      criteria: [
        { field: "occupation", label: "Occupation", expected: ["farmer"], prompt: "Is farming your primary occupation?", options: ["farmer", "student", "unemployed", "salaried"] },
        { field: "land_holding", label: "Cultivable Land", expected: ["yes"], prompt: "Does your family hold cultivable agricultural land?", options: ["yes", "no"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "Mandatory for e-KYC", tip: "Complete OTP or biometric e-KYC." },
        { name: "Land Ownership Record", mandatory: true, why: "Proves cultivable landholding", tip: "Verify survey numbers match Aadhaar." },
        { name: "DBT Bank Passbook", mandatory: true, why: "Direct installment payout", tip: "Ensure Aadhaar seeding at bank." }
      ],
      procedure: "1. Visit pmkisan.gov.in or nearest CSC.\n2. Select New Farmer Registration.\n3. Enter Aadhaar, land record details, and complete e-KYC."
    },
    {
      id: 3,
      code: "SCH-SEN-001",
      title: "Indira Gandhi National Old Age Pension Scheme (IGNOAPS)",
      category: "Senior Citizen Pensions",
      categorySlug: "senior-citizen-pensions",
      state: "All India",
      audience: "Senior Citizens (Age 60+) in BPL Households",
      description: "Reference profile for monthly social security pension for elderly citizens aged 60+.",
      benefits: "Monthly pension credited directly to bank/post office account.",
      url: "https://nsap.nic.in/",
      source: "NSAP Old Age Pension Reference",
      verifiedDate: "2026-11-22",
      keywords: "senior citizen old age pension elderly 60+ retired vridha",
      criteria: [
        { field: "age_group", label: "Age Group", expected: ["60_plus"], prompt: "Are you 60 years of age or older?", options: ["18-25", "26-40", "41-59", "60_plus"] },
        { field: "income_category", label: "Household Category", expected: ["bpl", "below_1l"], prompt: "Is your household under BPL / below 1 Lakh?", options: ["bpl", "below_1l", "below_2.5l", "above_2.5l"] }
      ],
      documents: [
        { name: "Age Proof (Aadhaar / Voter ID)", mandatory: true, why: "Verifies age 60+", tip: "Ensure DOB is clearly printed." },
        { name: "BPL / Ration Card", mandatory: true, why: "Confirms priority household status", tip: "Carry photocopy & original." }
      ],
      procedure: "1. Obtain application at Gram Panchayat / Municipal Ward Office.\n2. Attach age proof, BPL card, and passbook.\n3. Submit to local social welfare officer."
    },
    {
      id: 4,
      code: "SCH-EMP-001",
      title: "National Career Service (NCS) & Skill Training Assistance",
      category: "Employment Schemes",
      categorySlug: "employment-schemes",
      state: "All India",
      audience: "Job Seekers, Youth & Graduates",
      description: "Reference profile for free job matching, career counselling, and vocational skill linkages.",
      benefits: "Free verified job listings and skill center referrals.",
      url: "https://www.ncs.gov.in/",
      source: "National Career Service Reference",
      verifiedDate: "2026-11-28",
      keywords: "job employment career skill training apprenticeship udyogam rojgar",
      criteria: [
        { field: "age_group", label: "Age Group", expected: ["18-25", "26-40", "41-59"], prompt: "What is your age group?", options: ["under_18", "18-25", "26-40", "41-59", "60_plus"] }
      ],
      documents: [
        { name: "Aadhaar / Valid Photo ID", mandatory: true, why: "Verified job seeker registration", tip: "Keep phone ready for OTP." },
        { name: "Educational Certificates", mandatory: true, why: "Validates qualifications", tip: "Keep marksheets scanned." }
      ],
      procedure: "1. Visit www.ncs.gov.in.\n2. Register as Job Seeker.\n3. Add skills & apply to verified jobs."
    }
  ];

  let liveSchemesCache = null;
  let currentPage = "home";
  let activeSchemeId = 1;
  let chatState = { convId: null, lang: "en", schemeId: null, profile: {}, caseId: null, messages: [] };

  function esc(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  async function refreshBackendStatus() {
    const statusEl = document.getElementById("backendStatusText");
    const inp = document.getElementById("apiBaseInp");
    if (inp) inp.value = AFC.getApiBase();
    if (!AFC.hasBackendConfigured()) {
      if (statusEl) statusEl.textContent = "Static Frontend Mode (FastAPI Backend URL not configured — server features unavailable)";
      return false;
    }
    try {
      await AFC.api("/api/health");
      if (statusEl) statusEl.textContent = "Connected to FastAPI Backend (Live Database & AI)";
      const res = await AFC.api("/api/schemes");
      liveSchemesCache = res.schemes.map((s) => ({
        id: s.id,
        code: s.scheme_code,
        title: s.title,
        category: s.category?.name || "",
        categorySlug: s.category?.slug || "",
        state: s.state,
        audience: s.target_audience,
        description: s.description,
        benefits: s.benefits,
        url: s.official_url,
        source: s.source_title,
        verifiedDate: s.last_verified_date,
        keywords: `${s.title} ${s.description}`,
      }));
      return true;
    } catch (_e) {
      if (statusEl) statusEl.textContent = "Backend Unreachable — Displaying Offline Static Reference Data";
      return false;
    }
  }

  function getSchemes() {
    return liveSchemesCache || FALLBACK_SCHEMES;
  }
  function getSavedIds() { return JSON.parse(localStorage.getItem("jm_saved") || "[]"); }
  function setSavedIds(ids) { localStorage.setItem("jm_saved", JSON.stringify(ids)); }

  function showPage(page, param) {
    currentPage = page;
    if (param) activeSchemeId = Number(param);
    document.querySelectorAll(".spa-page").forEach((el) => {
      el.style.display = el.dataset.page === page ? "block" : "none";
    });
    document.querySelectorAll(".nav-link[data-nav]").forEach((a) => {
      a.classList.toggle("active", a.dataset.nav === page);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
    if (page === "schemes") renderSchemesGrid();
    if (page === "scheme-detail") renderSchemeDetail(activeSchemeId);
    if (page === "eligibility") renderEligibilityForm(activeSchemeId);
    if (page === "checklist") renderChecklist(activeSchemeId);
    if (page === "apply") renderApplyGuide(activeSchemeId);
    if (page === "dashboard") renderDashboard();
    if (page === "saved") renderSaved();
    if (page === "contact") loadStaticTickets();
    if (page === "auth") renderAuthNote();
  }
  window.JMNav = showPage;

  function renderPopular() {
    const el = document.getElementById("homePopularGrid");
    if (!el) return;
    el.innerHTML = getSchemes().slice(0, 6).map((s) => renderSchemeCardHtml(s)).join("");
  }

  function renderSchemeCardHtml(s) {
    const saved = getSavedIds();
    const docs = (s.documents || []).map((d) => `<li>${esc(d.name)}</li>`).join("") || "<li>Aadhaar Card, Bank Passbook &amp; Supporting Certificates</li>";
    return `
      <article class="card" style="display:flex; flex-direction:column; justify-content:space-between; gap:12px;">
        <div>
          <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:8px;">
            <span class="badge badge-teal">${esc(s.category)}</span>
            <button type="button" class="btn btn-sm btn-outline" onclick="listenStaticSummary('${esc(s.title)}', '${esc(s.benefits)}')" title="Listen aloud">🔊 Listen</button>
          </div>
          <h3 style="margin:0 0 6px; font-size:1.05rem;">${esc(s.title)}</h3>
          <p style="margin:0 0 10px; font-size:0.88rem; color:var(--text-muted);">${esc(s.benefits)}</p>
          <details class="doc-preview-box">
            <summary style="cursor:pointer; font-weight:600;">📄 Required Documents Preview</summary>
            <ul style="margin:6px 0 0; padding-left:18px;">${docs}</ul>
          </details>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button class="btn btn-sm btn-primary" onclick="openSchemeTab(${s.id}, 'eligibility')">✓ Quick Eligibility Check</button>
          <button class="btn btn-sm btn-outline" onclick="JMNav('scheme-detail', ${s.id})">Details</button>
          <button class="btn btn-sm btn-outline" onclick="toggleSaveStatic(${s.id})">${saved.includes(s.id) ? "★ Saved" : "☆ Save"}</button>
        </div>
      </article>
    `;
  }

  window.listenStaticSummary = function (title, benefit) {
    AFCVoice.speak(`${title}. ${benefit}`, AFC.getLang());
  };

  window.openSchemeTab = function (id, tab) {
    JMNav("scheme-detail", id);
    setTimeout(() => window.switchStaticSchemeTab && window.switchStaticSchemeTab(tab), 60);
  };

  window.quickPromptStatic = function (catSlug) {
    const sel = document.getElementById("sCat");
    if (sel) sel.value = catSlug;
    document.getElementById("sQuery").value = "";
    JMNav("schemes");
  };

  window.startStaticHeroVoice = function () {
    const mic = document.getElementById("heroMicBtnStatic");
    const inp = document.getElementById("homeSearchInp");
    const prev = document.getElementById("heroVoicePreviewStatic");
    if (!window.AFCVoice || !AFCVoice.isSTTSupported()) {
      AFC.showToast("Voice input needs Chrome or Edge. You can type your question in the box.", true);
      return;
    }
    if (AFCVoice.isRecording) {
      AFCVoice.stopListening();
      mic.classList.remove("recording");
      return;
    }
    mic.classList.add("recording");
    prev.style.display = "block";
    prev.textContent = AFC.getString("listeningPrompt");
    AFCVoice.startListening({
      langCode: AFC.getLang(),
      onStatus: (st) => { if (st === "idle") mic.classList.remove("recording"); },
      onResult: ({ transcript, isFinal }) => {
        inp.value = transcript;
        prev.textContent = isFinal ? `Heard: "${transcript}"` : `Listening: "${transcript}"...`;
      },
      onError: (msg) => {
        mic.classList.remove("recording");
        prev.style.display = "none";
        AFC.showToast(msg, true);
      }
    });
  };

  window.renderSchemesGrid = async function () {
    const q = (document.getElementById("sQuery")?.value || "").trim();
    const cat = document.getElementById("sCat")?.value || "";
    const state = document.getElementById("sState")?.value || "";
    const audience = document.getElementById("sAudience")?.value || "";
    let list = [];
    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const params = new URLSearchParams({ q, category: cat, state, audience });
        const res = await AFC.api(`/api/schemes/search?${params.toString()}`);
        list = res.schemes.map((s) => ({
          id: s.id, title: s.title, category: s.category?.name || "", benefits: s.benefits, description: s.description,
        }));
      } catch (_e) {}
    }
    if (!list.length && !AFC.hasBackendConfigured()) {
      const low = q.toLowerCase();
      list = getSchemes().filter((s) => {
        if (cat && s.categorySlug !== cat) return false;
        if (state && s.state && !s.state.toLowerCase().includes("all india") && !s.state.toLowerCase().includes(state.toLowerCase())) return false;
        if (audience && s.audience && !s.audience.toLowerCase().includes(audience.toLowerCase())) return false;
        if (!low) return true;
        const hay = `${s.title} ${s.description} ${s.benefits} ${s.keywords} ${s.category} ${s.audience}`.toLowerCase();
        return low.split(/\s+/).some((w) => w.length > 2 && hay.includes(w));
      });
    }
    document.getElementById("schemesCountStatic").textContent = `Showing ${list.length} government scheme(s)`;
    document.getElementById("schemesGridStatic").innerHTML = list.length ? list.map((s) => renderSchemeCardHtml(s)).join("") : `<div class="card">No approved scheme matched your search.</div>`;
  };

  window.toggleSaveStatic = async function (id) {
    if (AFC.hasBackendConfigured() && localStorage.getItem("jm_auth_token")) {
      try {
        const res = await AFC.api(`/api/schemes/${id}/save`, { method: "POST" });
        AFC.showToast(res.saved ? "Saved to your account." : "Removed from saved schemes.");
      } catch (e) { AFC.showToast(e.message, true); return; }
    }
    const saved = getSavedIds();
    const idx = saved.indexOf(id);
    if (idx >= 0) saved.splice(idx, 1); else saved.push(id);
    setSavedIds(saved);
    if (currentPage === "schemes") renderSchemesGrid();
    if (currentPage === "saved") renderSaved();
  };

  async function renderSchemeDetail(id) {
    let s = getSchemes().find((x) => x.id === id) || getSchemes()[0];
    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const res = await AFC.api(`/api/schemes/${id}`);
        const d = res.scheme;
        s = {
          id: d.id, code: d.scheme_code, title: d.title, category: d.category?.name || "",
          state: d.state, audience: d.target_audience, description: d.description,
          benefits: d.benefits, url: d.official_url, source: d.source_title,
          verifiedDate: d.last_verified_date, procedure: d.application_procedure,
          criteria: d.criteria.map((c) => ({ field: c.field_name, label: c.label, expected: [], prompt: c.question_prompt, options: [] })),
          documents: d.required_documents.map((x) => ({ name: x.document_name, why: x.why_required, tip: x.preparation_tip })),
        };
      } catch (_e) {}
    }
    activeSchemeId = s.id;
    const savedState = JSON.parse(localStorage.getItem("jm_chk_" + s.id) || "{}");
    const criteriaHtml = (s.criteria || []).map((c) => `
      <div class="form-group">
        <label class="form-label">${esc(c.prompt)}</label>
        <select class="form-control inline-st-elig" data-field="${esc(c.field)}">
          <option value="">-- Select --</option>
          ${(c.options || []).map((o) => `<option value="${esc(o)}">${esc(o.replace(/_/g, " "))}</option>`).join("")}
        </select>
      </div>
    `).join("");

    document.getElementById("schemeDetailContainer").innerHTML = `
      <div class="card" style="margin-bottom:18px;">
        <span class="badge badge-teal">${esc(s.category)}</span>
        <span class="badge badge-green">Verified Reference (${esc(s.verifiedDate)})</span>
        <h1 style="margin:8px 0 4px;">${esc(s.title)}</h1>
        <p style="margin:0 0 12px; color:var(--text-muted);">${esc(s.benefits)}</p>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button class="btn btn-outline" onclick="listenStaticSummary('${esc(s.title)}', '${esc(s.benefits)}')">🔊 Listen</button>
          <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">Official Portal ↗</a>
          <button class="btn btn-accent" onclick="JMNav('apply', ${s.id})">Step-by-Step Guide</button>
        </div>
      </div>

      <div class="tab-bar" role="tablist">
        <button type="button" class="btn btn-outline st-tab-btn active" data-tab="overview" onclick="switchStaticSchemeTab('overview')">1. Overview</button>
        <button type="button" class="btn btn-outline st-tab-btn" data-tab="eligibility" onclick="switchStaticSchemeTab('eligibility')">2. Eligibility Check</button>
        <button type="button" class="btn btn-outline st-tab-btn" data-tab="documents" onclick="switchStaticSchemeTab('documents')">3. Required Documents</button>
      </div>

      <div id="st-tab-overview" class="st-tab-panel">
        <div class="grid grid-2">
          <div class="card">
            <h3>About This Scheme</h3>
            <p>${esc(s.description)}</p>
            <p><strong>Who Can Benefit:</strong> ${esc(s.audience)} (${esc(s.state)})</p>
            <p><strong>Approved Source:</strong> ${esc(s.source)}</p>
          </div>
          <div class="card">
            <h3>How to Apply</h3>
            <pre style="white-space:pre-wrap; font-family:inherit;">${esc(s.procedure)}</pre>
          </div>
        </div>
      </div>

      <div id="st-tab-eligibility" class="st-tab-panel" style="display:none;">
        <div class="grid grid-2">
          <div class="card">
            <h3>Quick Eligibility Check</h3>
            <form onsubmit="runInlineStaticElig(event, ${s.id})">
              ${criteriaHtml || "<p>Select this scheme in Eligibility Guidance for full checks.</p>"}
              <button type="submit" class="btn btn-primary">Check My Eligibility</button>
            </form>
          </div>
          <div class="card">
            <h3>Guidance Result</h3>
            <div id="inlineStaticEligOut">Answer the questions on the left to check matching criteria.</div>
          </div>
        </div>
      </div>

      <div id="st-tab-documents" class="st-tab-panel" style="display:none;">
        <div class="card">
          <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; margin-bottom:12px;">
            <h3 style="margin:0;">Required Documents Checklist</h3>
            <button type="button" class="btn btn-sm btn-outline" onclick="window.print()">🖨️ Print Checklist</button>
          </div>
          <div class="grid grid-2">
            ${(s.documents || []).map((d) => {
              const st = savedState[d.name] || "missing";
              return `
                <div style="border:1px solid var(--border); border-radius:10px; padding:12px;">
                  <strong>${esc(d.name)}</strong>
                  <p style="margin:4px 0; font-size:0.86rem;">${esc(d.why)}</p>
                  <select class="form-control" onchange="saveChkStatus(${s.id}, '${esc(d.name)}', this.value)">
                    <option value="available" ${st === "available" ? "selected" : ""}>Available</option>
                    <option value="missing" ${st === "missing" ? "selected" : ""}>Missing</option>
                    <option value="needs_verification" ${st === "needs_verification" ? "selected" : ""}>Needs Verification</option>
                  </select>
                </div>
              `;
            }).join("")}
          </div>
        </div>
      </div>
    `;
  }

  window.switchStaticSchemeTab = function (tab) {
    document.querySelectorAll(".st-tab-panel").forEach((p) => { p.style.display = p.id === `st-tab-${tab}` ? "block" : "none"; });
    document.querySelectorAll(".st-tab-btn").forEach((b) => { b.classList.toggle("active", b.dataset.tab === tab); });
  };

  window.runInlineStaticElig = function (e, sid) {
    e.preventDefault();
    const s = getSchemes().find((x) => x.id === sid) || FALLBACK_SCHEMES[0];
    const prof = {};
    document.querySelectorAll(".inline-st-elig").forEach((el) => { if (el.value) prof[el.dataset.field] = el.value; });
    const matched = [], missing = [], mismatched = [];
    (s.criteria || []).forEach((c) => {
      const v = prof[c.field];
      if (!v) missing.push(c.label);
      else if (c.expected.includes("all") || c.expected.includes(v)) matched.push(`${c.label}: ${v}`);
      else mismatched.push(c.label);
    });
    const status = mismatched.length ? "Criteria not matched" : (missing.length ? "More information required" : "Potential match");
    const badge = mismatched.length ? "badge-red" : (missing.length ? "badge-yellow" : "badge-green");
    document.getElementById("inlineStaticEligOut").innerHTML = `
      <span class="badge ${badge}">${status}</span>
      <p style="margin-top:10px;"><strong>Matched:</strong> ${matched.join(", ") || "None yet"}<br>
      <strong>Missing:</strong> ${missing.join(", ") || "None"}<br>
      <strong>Mismatched:</strong> ${mismatched.join(", ") || "None"}</p>
      <div class="alert alert-warn">Informational guidance only — NOT an official government eligibility decision.</div>
      <div style="margin-top:10px;"><button type="button" class="btn btn-sm btn-secondary" onclick="switchStaticSchemeTab('documents')">View Required Documents →</button></div>
    `;
  };

  const PHRASES = {
    en: { state: "Which state are you studying or residing in?", income: "What is your approximate annual family income bracket?", land: "Does your family hold cultivable agricultural land (Yes/No)?", age: "Which age group are you in (e.g., 18-25 or 60+)?", noise: "Low audio clarity detected. Please edit or repeat clearly.", unrelated: "I am JanMitra AI, focused strictly on Indian government schemes, eligibility, and document guidance.", unsupported: "No administrator-approved scheme matched that request. I never invent official schemes." },
    te: { state: "మీరు ఏ రాష్ట్రంలో చదువుతున్నారు లేదా నివసిస్తున్నారు?", income: "మీ కుటుంబ వార్షిక ఆదాయం ఎంత ఉంటుంది?", land: "మీ కుటుంబానికి వ్యవసాయ భూమి ఉందా? (అవును / కాదు)", age: "మీ వయస్సు వర్గం ఏమిటి?", noise: "వాయిస్‌లో శబ్దం ఎక్కువగా ఉంది. దయచేసి సరిచేసి పంపండి.", unrelated: "నేను JanMitra AI సహాయకుడిని. ప్రభుత్వ పథకాల గురించి మాత్రమే సహాయం చేయగలను.", unsupported: "ఆ పథకం గురించి అడ్మిన్ ఆమోదించిన సమాచారం లేదు." },
    hi: { state: "आप किस राज्य में पढ़ाई या निवास कर रहे हैं?", income: "आपके परिवार की वार्षिक आय कितनी है?", land: "क्या आपके परिवार के पास कृषि भूमि है?", age: "आपकी आयु वर्ग क्या है?", noise: "आवाज़ में शोर पाया गया। कृपया टेक्स्ट सुधारें।", unrelated: "मैं JanMitra AI हूँ और केवल सरकारी योजनाओं में मदद करता हूँ।", unsupported: "इस विषय पर कोई स्वीकृत सरकारी योजना नहीं मिली।" }
  };
  function pText(lang, key) { return (PHRASES[lang] || PHRASES.en)[key] || PHRASES.en[key]; }

  window.sendStaticChat = async function (overrideText, conf = 1.0, wasCorrected = false) {
    const inp = document.getElementById("staticChatInput");
    const text = (overrideText !== undefined ? overrideText : inp.value).trim();
    if (!text) return;
    if (overrideText === undefined) inp.value = "";
    appendStaticMsg("user", esc(text), { rawText: text });

    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const data = await AFC.api("/api/chat", {
          method: "POST",
          body: JSON.stringify({
            conversation_id: chatState.convId,
            message: text,
            language: chatState.lang,
            transcript_confidence: conf,
            was_corrected: wasCorrected,
          }),
        });
        chatState.convId = data.conversation_id;
        chatState.lang = data.language;
        chatState.profile = data.collected_profile || {};
        chatState.caseId = data.case_id;
        if (data.active_scheme) chatState.schemeId = data.active_scheme.id;
        appendStaticMsg("assistant", AFC.formatMarkdownLite(data.reply), { sources: data.sources });
        if (document.getElementById("staticAutoSpeak")?.checked) AFCVoice.speak(data.reply, data.language);
        renderChatSidebar(data.active_scheme, data.eligibility_preview, data.case_file_pdf_url);
        return;
      } catch (_err) {}
    }

    // Offline Static Fallback when no FastAPI backend URL is configured
    const low = text.toLowerCase();
    if (low.includes("english")) chatState.lang = "en";
    else if (low.includes("telugu")) chatState.lang = "te";
    else if (low.includes("hindi")) chatState.lang = "hi";

    let reply = "";
    if (conf < 0.65 || low.includes("[noise]") || low.includes("???")) {
      reply = pText(chatState.lang, "noise");
    } else if (["cricket", "ipl", "movie", "recipe", "weather"].some((w) => low.includes(w))) {
      reply = pText(chatState.lang, "unrelated");
    } else {
      if (low.includes("b.tech") || low.includes("btech") || low.includes("chaduvutunna") || low.includes("student")) {
        chatState.profile.student_status = "enrolled";
        chatState.profile.education_level = "btech";
      }
      ["telangana", "andhra pradesh", "tamil nadu", "karnataka", "maharashtra", "kerala", "west bengal"].forEach((st) => {
        if (low.includes(st)) chatState.profile.state = st.replace(/\b\w/g, (c) => c.toUpperCase());
      });
      if (low.includes("2.5") || low.includes("below 1") || low.includes("bpl")) chatState.profile.income_category = "below_2.5l";
      if (low.includes("farmer") || low.includes("kisan") || low.includes("rythu")) chatState.profile.occupation = "farmer";
      if (low.includes("yes") || low.includes("avunu")) chatState.profile.land_holding = "yes";

      let scheme = FALLBACK_SCHEMES.find((s) => s.id === chatState.schemeId) || FALLBACK_SCHEMES.find((s) => s.keywords.split(" ").some((k) => low.includes(k)));
      if (!scheme) {
        reply = pText(chatState.lang, "unsupported");
      } else {
        chatState.schemeId = scheme.id;
        activeSchemeId = scheme.id;
        const missing = scheme.criteria.find((c) => !chatState.profile[c.field]);
        if (missing) {
          const qKey = missing.field === "state" ? "state" : (missing.field === "income_category" ? "income" : (missing.field === "land_holding" ? "land" : "age"));
          reply = `**${scheme.title}** — ${scheme.benefits}\n\n${pText(chatState.lang, qKey)}`;
        } else {
          const docs = scheme.documents.map((d) => d.name).join(", ");
          reply = `**${scheme.title}** appears to be a **Potential match** (informational guidance only — NOT an official government decision).\n\n**Required Documents:** ${docs}.\n\nSource: ${scheme.source} (${scheme.url})`;
        }
        renderChatSidebar({ id: scheme.id, title: scheme.title }, null, null);
      }
    }
    chatState.messages.push({ sender: "user", text }, { sender: "assistant", text: reply });
    const all = JSON.parse(localStorage.getItem("jm_convs") || "[]");
    localStorage.setItem("jm_convs", JSON.stringify([{ lang: chatState.lang, messages: chatState.messages }, ...all.slice(0, 9)]));
    appendStaticMsg("assistant", AFC.formatMarkdownLite(reply));
    if (document.getElementById("staticAutoSpeak")?.checked) AFCVoice.speak(reply, chatState.lang);
  };

  function appendStaticMsg(sender, html, meta = {}) {
    const box = document.getElementById("staticChatMessages");
    const div = document.createElement("div");
    div.className = `msg ${sender === "user" ? "msg-user" : "msg-bot"}`;
    let extra = "";
    if (sender === "user" && meta.rawText) {
      extra = `<div style="margin-top:5px;"><button type="button" class="btn btn-sm" style="padding:2px 6px; font-size:0.72rem; background:rgba(255,255,255,0.2); color:#fff;" onclick="editStaticSpeech('${esc(meta.rawText)}')">✎ Fix Speech</button></div>`;
    }
    if (sender === "assistant" && meta.sources?.length) {
      extra = `<div style="margin-top:8px; padding-top:6px; border-top:1px solid var(--border); font-size:0.78rem;"><strong>Sources:</strong> ${meta.sources.map((s) => esc(s.source_title)).join(", ")}</div>`;
    }
    div.innerHTML = html + extra;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  window.editStaticSpeech = function (oldText) {
    const fixed = prompt("Correct recognized text:", oldText);
    if (fixed) sendStaticChat(fixed, 1.0, true);
  };

  function renderChatSidebar(schemeObj, eligPreview, pdfUrl) {
    const p = chatState.profile;
    document.getElementById("staticContextBox").innerHTML = Object.keys(p).length
      ? Object.entries(p).map(([k, v]) => `<div><strong>${esc(k)}:</strong> ${esc(v)}</div>`).join("")
      : "No attributes captured yet.";
    if (schemeObj) {
      document.getElementById("staticActiveSchemeBox").style.display = "block";
      document.getElementById("staticActiveSchemeTitle").textContent = schemeObj.title;
      document.getElementById("staticEligSummary").textContent = eligPreview ? `Status: ${eligPreview.status_label}` : "";
      const fullPdf = pdfUrl ? `${AFC.getApiBase()}${pdfUrl}` : "";
      document.getElementById("staticActiveSchemeBtns").innerHTML = `
        <button class="btn btn-sm btn-primary" onclick="JMNav('eligibility', ${schemeObj.id})">Eligibility</button>
        <button class="btn btn-sm btn-secondary" onclick="JMNav('checklist', ${schemeObj.id})">Checklist</button>
        <button class="btn btn-sm btn-accent" onclick="JMNav('apply', ${schemeObj.id})">Apply Guide</button>
        ${fullPdf ? `<a href="${esc(fullPdf)}" target="_blank" class="btn btn-sm btn-highlight">📄 Case PDF</a>` : ""}
      `;
    }
  }

  window.resetStaticChat = function () {
    chatState = { convId: null, lang: AFC.getLang(), schemeId: null, profile: {}, caseId: null, messages: [] };
    document.getElementById("staticChatMessages").innerHTML = `<div class="msg msg-bot"><strong>JanMitra AI:</strong> Started a new consultation. How can I assist you?</div>`;
    document.getElementById("staticContextBox").textContent = "No attributes captured yet.";
    document.getElementById("staticActiveSchemeBox").style.display = "none";
  };

  window.switchStaticLang = function (code) {
    chatState.lang = code;
    AFC.setLang(code);
    document.querySelectorAll(".static-lang-pill").forEach((b) => {
      b.classList.toggle("btn-primary", b.dataset.lang === code);
      b.classList.toggle("btn-outline", b.dataset.lang !== code);
    });
    const st = document.getElementById("staticVoiceStatus");
    if (st) st.textContent = `Voice Ready (${AFCVoice.getLocale(code)})`;
  };

  window.toggleStaticMic = function () {
    const mic = document.getElementById("staticMicBtn");
    if (AFCVoice.isRecording) { AFCVoice.stopListening(); mic.classList.remove("recording"); return; }
    mic.classList.add("recording");
    AFCVoice.startListening({
      langCode: chatState.lang,
      onStatus: (st, label) => {
        const el = document.getElementById("staticVoiceStatus");
        if (el) el.textContent = label;
        if (st === "idle") mic.classList.remove("recording");
      },
      onResult: ({ transcript, confidence, isFinal }) => {
        document.getElementById("staticChatInput").value = transcript;
        if (isFinal && confidence < 0.65) AFC.showToast("Unclear speech detected — please verify before sending.", true);
      },
      onError: (msg) => { mic.classList.remove("recording"); AFC.showToast(msg, true); },
      onNoiseLevel: (pct) => { document.getElementById("staticNoiseBar").style.width = `${pct}%`; }
    });
  };

  window.renderEligibilityForm = async function (schemeId) {
    const sel = document.getElementById("eligSchemeSelStatic");
    sel.innerHTML = getSchemes().map((s) => `<option value="${s.id}">${esc(s.title)}</option>`).join("");
    if (schemeId) sel.value = String(schemeId);
    const sid = Number(sel.value);
    let questions = [];
    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const res = await AFC.api(`/api/eligibility/questions?scheme_id=${sid}`);
        questions = res.questions;
      } catch (_e) {}
    }
    if (!questions.length) {
      const s = FALLBACK_SCHEMES.find((x) => x.id === sid) || FALLBACK_SCHEMES[0];
      questions = s.criteria.map((c) => ({ field_name: c.field, prompt: c.prompt, options: c.options }));
    }
    document.getElementById("eligQuestionsStatic").innerHTML = questions.map((q) => `
      <div class="form-group">
        <label class="form-label">${esc(q.prompt)}</label>
        <select class="form-control elig-q-static" data-field="${esc(q.field_name)}" onchange="updateStEligProgress()">
          <option value="">-- Select --</option>
          ${(q.options || []).map((o) => `<option value="${esc(o)}">${esc(o.replace(/_/g, " "))}</option>`).join("")}
        </select>
      </div>
    `).join("");
    updateStEligProgress();
  };

  window.updateStEligProgress = function () {
    const fields = Array.from(document.querySelectorAll(".elig-q-static"));
    const ans = fields.filter((f) => f.value.trim() !== "").length;
    const tot = fields.length;
    const lbl = document.getElementById("stEligProgLabel");
    const bar = document.getElementById("stEligProgBar");
    if (lbl) lbl.textContent = `${ans} of ${tot} answered`;
    if (bar) bar.style.width = tot ? `${Math.round((ans / tot) * 100)}%` : "0%";
  };

  window.evaluateStaticEligibility = async function (e) {
    e.preventDefault();
    const sid = Number(document.getElementById("eligSchemeSelStatic").value);
    const prof = {};
    document.querySelectorAll(".elig-q-static").forEach((el) => { if (el.value) prof[el.dataset.field] = el.value; });

    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const res = await AFC.api("/api/eligibility/check", {
          method: "POST",
          body: JSON.stringify({ scheme_id: sid, profile: prof }),
        });
        const ev = res.evaluation;
        const badge = ev.status === "potential_match" ? "badge-green" : (ev.status === "criteria_not_matched" ? "badge-red" : "badge-yellow");
        document.getElementById("eligOutStatic").innerHTML = `
          <span class="badge ${badge}">${esc(ev.status_label)}</span>
          <span class="badge badge-teal" style="margin-left:6px;">Case: ${esc(res.case_reference || ("JM-CASE-" + res.case_id))}</span>
          <p style="margin-top:10px;">${esc(ev.recommended_action)}</p>
          <div class="alert alert-warn">${esc(ev.disclaimer)}</div>
          <div style="margin-top:12px; display:flex; gap:8px; flex-wrap:wrap;">
            <a href="${AFC.getApiBase()}/api/cases/${res.case_id}/pdf" target="_blank" class="btn btn-sm btn-primary">📄 Download Case File PDF</a>
            <button class="btn btn-sm btn-secondary" onclick="JMNav('checklist', ${sid})">Document Checklist</button>
          </div>
        `;
        return;
      } catch (err) { AFC.showToast(err.message, true); return; }
    }

    const s = FALLBACK_SCHEMES.find((x) => x.id === sid) || FALLBACK_SCHEMES[0];
    const matched = [], missing = [], mismatched = [];
    s.criteria.forEach((c) => {
      const v = prof[c.field];
      if (!v) missing.push(c.label);
      else if (c.expected.includes("all") || c.expected.includes(v)) matched.push(`${c.label}: ${v}`);
      else mismatched.push(c.label);
    });
    const status = mismatched.length ? "Criteria not matched" : (missing.length ? "More information required" : "Potential match");
    const badge = mismatched.length ? "badge-red" : (missing.length ? "badge-yellow" : "badge-green");
    document.getElementById("eligOutStatic").innerHTML = `
      <span class="badge ${badge}">${status}</span>
      <p style="margin-top:10px;"><strong>Matched:</strong> ${matched.join(", ") || "None yet"}<br>
      <strong>Missing:</strong> ${missing.join(", ") || "None"}<br>
      <strong>Mismatched:</strong> ${mismatched.join(", ") || "None"}</p>
      <div class="alert alert-warn">Informational guidance only — NOT an official government eligibility decision.</div>
      <div style="margin-top:12px; display:flex; gap:8px;">
        <button class="btn btn-sm btn-secondary" onclick="JMNav('checklist', ${s.id})">Open Checklist</button>
        <button class="btn btn-sm btn-outline" onclick="window.print()">Print Report</button>
      </div>
    `;
  };

  window.renderChecklist = async function (schemeId) {
    const sel = document.getElementById("chkSchemeSelStatic");
    sel.innerHTML = getSchemes().map((s) => `<option value="${s.id}">${esc(s.title)}</option>`).join("");
    if (schemeId) sel.value = String(schemeId);
    const sid = Number(sel.value);

    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      try {
        const res = await AFC.api("/api/checklist/generate", {
          method: "POST",
          body: JSON.stringify({ scheme_id: sid }),
        });
        const avail = res.items.filter((i) => i.status === "available").length;
        const tot = res.items.length;
        if (document.getElementById("stChkSummary")) {
          document.getElementById("stChkSummary").textContent = `${avail} of ${tot} documents marked Available`;
          document.getElementById("stChkBar").style.width = tot ? `${Math.round((avail / tot) * 100)}%` : "0%";
        }
        document.getElementById("chkBodyStatic").innerHTML = res.items.map((item) => `
          <tr>
            <td><strong>${esc(item.document_name)}</strong></td>
            <td>${esc(item.why_required)}<br><small style="color:var(--text-muted);">${esc(item.preparation_tip)}</small></td>
            <td>
              <select class="form-control" onchange="updateBackendChk(${item.id}, this.value)">
                <option value="available" ${item.status === "available" ? "selected" : ""}>Available</option>
                <option value="missing" ${item.status === "missing" ? "selected" : ""}>Missing</option>
                <option value="needs_verification" ${item.status === "needs_verification" ? "selected" : ""}>Needs Verification</option>
              </select>
            </td>
          </tr>
        `).join("");
        return;
      } catch (_e) {}
    }

    const s = FALLBACK_SCHEMES.find((x) => x.id === sid) || FALLBACK_SCHEMES[0];
    const savedState = JSON.parse(localStorage.getItem("jm_chk_" + s.id) || "{}");
    const availLocal = s.documents.filter((d) => (savedState[d.name] || "missing") === "available").length;
    if (document.getElementById("stChkSummary")) {
      document.getElementById("stChkSummary").textContent = `${availLocal} of ${s.documents.length} documents marked Available`;
      document.getElementById("stChkBar").style.width = s.documents.length ? `${Math.round((availLocal / s.documents.length) * 100)}%` : "0%";
    }
    document.getElementById("chkBodyStatic").innerHTML = s.documents.map((d) => {
      const st = savedState[d.name] || "missing";
      return `
        <tr>
          <td><strong>${esc(d.name)}</strong></td>
          <td>${esc(d.why)}<br><small style="color:var(--text-muted);">${esc(d.tip)}</small></td>
          <td>
            <select class="form-control" onchange="saveChkStatus(${s.id}, '${esc(d.name)}', this.value)">
              <option value="available" ${st === "available" ? "selected" : ""}>Available</option>
              <option value="missing" ${st === "missing" ? "selected" : ""}>Missing</option>
              <option value="needs_verification" ${st === "needs_verification" ? "selected" : ""}>Needs Verification</option>
            </select>
          </td>
        </tr>
      `;
    }).join("");
  };

  window.updateBackendChk = async function (itemId, val) {
    await AFC.api(`/api/checklists/items/${itemId}`, { method: "PATCH", body: JSON.stringify({ status: val }) });
    AFC.showToast("Checklist saved to database.");
  };

  window.saveChkStatus = function (sid, docName, val) {
    const st = JSON.parse(localStorage.getItem("jm_chk_" + sid) || "{}");
    st[docName] = val;
    localStorage.setItem("jm_chk_" + sid, JSON.stringify(st));
    AFC.showToast("Checklist updated locally.");
  };

  window.downloadStaticChecklistPdf = function () {
    const sid = Number(document.getElementById("chkSchemeSelStatic").value);
    if (AFC.hasBackendConfigured() && liveSchemesCache) {
      window.open(`${AFC.getApiBase()}/api/schemes/${sid}/checklist-pdf`, "_blank");
    } else {
      AFC.showToast("Server PDF generation requires a connected FastAPI backend. Using browser Print dialog instead.", true);
      window.print();
    }
  };

  window.runStaticOcr = async function (e) {
    e.preventDefault();
    const out = document.getElementById("staticOcrOut");
    if (!AFC.hasBackendConfigured()) {
      out.innerHTML = `<div class="alert alert-warn">Document OCR Assistant is unavailable until a FastAPI Backend URL is configured.</div>`;
      return;
    }
    const f = document.getElementById("staticOcrFile").files[0];
    const fd = new FormData();
    fd.append("file", f);
    try {
      const res = await AFC.api("/api/documents/ocr", { method: "POST", body: fd });
      out.innerHTML = res.available
        ? `<div class="alert"><strong>Detected:</strong> ${esc(res.analysis.detected_document_type)}<br>${esc(res.analysis.extracted_preview)}</div>`
        : `<div class="alert alert-warn">${esc(res.reason)}</div>`;
    } catch (err) {
      out.innerHTML = `<div class="alert alert-warn">${esc(err.message)}</div>`;
    }
  };

  function renderApplyGuide(id) {
    const s = getSchemes().find((x) => x.id === id) || getSchemes()[0];
    document.getElementById("applyGuideContainer").innerHTML = `
      <div class="card">
        <h2>${esc(s.title)}</h2>
        <p><strong>1. Introduction:</strong> ${esc(s.description)}</p>
        <p><strong>2. Official Portal:</strong> <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.url)} ↗</a></p>
        <div class="alert alert-warn">Preparation Guidance Only — JanMitra AI does not submit official government applications.</div>
      </div>
    `;
  }

  function renderDashboard() {
    const convs = JSON.parse(localStorage.getItem("jm_convs") || "[]");
    const saved = getSavedIds();
    document.getElementById("dashSavedStatic").innerHTML = saved.length
      ? saved.map((id) => {
          const s = getSchemes().find((x) => x.id === id);
          return s ? `<div style="padding:6px 0;"><button class="btn btn-sm btn-outline" onclick="JMNav('scheme-detail', ${s.id})">${esc(s.title)}</button></div>` : "";
        }).join("")
      : "<p>No saved schemes yet.</p>";
    document.getElementById("dashConvsStatic").innerHTML = convs.length
      ? convs.map((c) => `<div style="padding:6px 0; border-bottom:1px solid var(--border);"><strong>Language: ${esc(c.lang)}</strong> • ${c.messages.length} message(s)</div>`).join("")
      : "<p>No local conversations yet.</p>";
  }

  window.clearStaticConvs = async function () {
    if (AFC.hasBackendConfigured()) {
      try { await AFC.api("/api/conversations", { method: "DELETE" }); } catch (_e) {}
    }
    localStorage.removeItem("jm_convs");
    renderDashboard();
    AFC.showToast("Conversations cleared.");
  };

  window.deleteStaticUserData = async function () {
    if (AFC.hasBackendConfigured() && localStorage.getItem("jm_auth_token")) {
      try { await AFC.api("/api/auth/account", { method: "DELETE" }); } catch (_e) {}
    }
    localStorage.clear();
    AFC.showToast("Stored local and session data deleted.");
    JMNav("home");
  };

  window.saveBackendUrl = async function (e) {
    e.preventDefault();
    AFC.setApiBase(document.getElementById("apiBaseInp").value);
    const ok = await refreshBackendStatus();
    AFC.showToast(ok ? "Connected to FastAPI Backend!" : "Could not reach backend health endpoint.", !ok);
  };

  function renderSaved() {
    const saved = getSavedIds();
    const list = getSchemes().filter((s) => saved.includes(s.id));
    document.getElementById("savedGridStatic").innerHTML = list.length
      ? list.map((s) => `<div class="card"><h3>${esc(s.title)}</h3><button class="btn btn-sm btn-primary" onclick="JMNav('scheme-detail', ${s.id})">Open</button> <button class="btn btn-sm btn-outline" onclick="toggleSaveStatic(${s.id})">Remove</button></div>`).join("")
      : `<div class="card">No saved schemes yet.</div>`;
  }

  window.submitStaticAssist = async function (e) {
    e.preventDefault();
    const box = document.getElementById("stAssistStatus");
    if (!AFC.hasBackendConfigured()) {
      box.innerHTML = `<div class="alert alert-warn">Ticket submission requires a connected FastAPI backend. Configure your server URL on the Dashboard.</div>`;
      return;
    }
    try {
      const res = await AFC.api("/api/support/tickets", {
        method: "POST",
        body: JSON.stringify({
          contact_info: document.getElementById("stAssistContact").value,
          subject: "Citizen Assistance Request",
          description: document.getElementById("stAssistMsg").value,
        }),
      });
      e.target.reset();
      box.innerHTML = `<div class="alert">Ticket <strong>${esc(res.ticket_code)}</strong> created (Status: ${esc(res.status)}).</div>`;
      loadStaticTickets();
    } catch (err) {
      box.innerHTML = `<div class="alert alert-warn">${esc(err.message)}</div>`;
    }
  };

  async function loadStaticTickets() {
    const el = document.getElementById("stTicketsList");
    if (!AFC.hasBackendConfigured()) {
      el.textContent = "Ticket tracking unavailable without a configured FastAPI backend.";
      return;
    }
    try {
      const res = await AFC.api("/api/support/tickets");
      el.innerHTML = res.tickets.length
        ? res.tickets.map((t) => `<div style="padding:6px 0; border-bottom:1px solid var(--border);"><strong>${esc(t.ticket_code)}</strong> (${esc(t.status)}) — ${esc(t.comment)}</div>`).join("")
        : "No assistance tickets submitted yet.";
    } catch (_e) {}
  }

  function renderAuthNote() {
    const el = document.getElementById("stAuthNote");
    el.textContent = AFC.hasBackendConfigured()
      ? "Connected to FastAPI authentication API."
      : "Authentication requires a connected FastAPI backend. You can browse public schemes in Guest Mode or configure your Backend URL in Dashboard.";
  }

  window.submitStaticLogin = async function (e) {
    e.preventDefault();
    if (!AFC.hasBackendConfigured()) {
      AFC.showToast("Authentication unavailable: FastAPI backend URL is not configured.", true);
      return;
    }
    try {
      const res = await AFC.api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: document.getElementById("stLoginEmail").value,
          password: document.getElementById("stLoginPass").value,
        }),
      });
      localStorage.setItem("jm_auth_token", res.access_token);
      AFC.showToast("Signed in!");
      JMNav("dashboard");
    } catch (err) { AFC.showToast(err.message, true); }
  };

  window.submitAdminBackendLogin = async function (e) {
    e.preventDefault();
    const st = document.getElementById("admAuthStatus");
    if (!AFC.hasBackendConfigured()) {
      st.innerHTML = `<div class="alert alert-warn">Admin authentication unavailable: connect your FastAPI backend URL first.</div>`;
      return;
    }
    try {
      const res = await AFC.api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: document.getElementById("admEmail").value,
          password: document.getElementById("admPass").value,
        }),
      });
      if (res.user.role !== "admin") throw new Error("Access denied: Administrator privileges required.");
      localStorage.setItem("jm_auth_token", res.access_token);
      const ov = await AFC.api("/api/admin/overview");
      document.getElementById("adminGateStatic").style.display = "none";
      document.getElementById("adminPanelStatic").style.display = "block";
      document.getElementById("admLiveStats").innerHTML = `
        <p>Approved Schemes: ${ov.metrics.approved_schemes} / ${ov.metrics.total_schemes} | Conversations: ${ov.metrics.total_conversations}</p>
        <a href="${AFC.getApiBase()}/admin" target="_blank" class="btn btn-primary">Open Full Server Admin Dashboard ↗</a>
      `;
    } catch (err) {
      st.innerHTML = `<div class="alert alert-warn">${esc(err.message)}</div>`;
    }
  };

  window.logoutStaticAdmin = function () {
    localStorage.removeItem("jm_auth_token");
    document.getElementById("adminGateStatic").style.display = "block";
    document.getElementById("adminPanelStatic").style.display = "none";
  };

  document.addEventListener("DOMContentLoaded", async () => {
    const langSel = document.getElementById("globalLangSelect");
    if (langSel) {
      langSel.innerHTML = LANGUAGES.map((l) => `<option value="${l.code}">${l.native} (${l.name})</option>`).join("");
      langSel.value = AFC.getLang();
    }
    const pills = document.getElementById("staticLangPills");
    if (pills) {
      pills.innerHTML = LANGUAGES.map((l) => `<button type="button" class="btn btn-sm static-lang-pill ${l.code === AFC.getLang() ? 'btn-primary' : 'btn-outline'}" data-lang="${l.code}" onclick="switchStaticLang('${l.code}')">${l.native}</button>`).join("");
    }
    await refreshBackendStatus();
    renderPopular();
    showPage("home");
  });
})();
