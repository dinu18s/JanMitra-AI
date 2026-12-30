/* JanMitra AI - Client-Side Static Runtime for GitHub Pages */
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

  const DEFAULT_SCHEMES = [
    {
      id: 1,
      code: "SCH-EDU-001",
      title: "Post-Matric Scholarship for Higher & Technical Education",
      category: "Student Scholarships",
      categorySlug: "student-scholarships",
      state: "All India (State-implemented via NSP)",
      audience: "Students (Undergraduate / B.Tech / Diploma / PG)",
      description: "Demonstration reference profile for central & state-linked Post-Matric Scholarships supporting college, B.Tech, polytechnic, and postgraduate students from eligible households.",
      benefits: "Tuition fee reimbursement and annual academic/maintenance allowance (verify exact state/central amounts on scholarships.gov.in).",
      url: "https://scholarships.gov.in/",
      source: "National Scholarship Portal (NSP) Reference Guidelines",
      verifiedDate: "2026-11-15",
      deadline: "Annual academic window (verify on NSP)",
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
      description: "Demonstration reference for income support to eligible cultivable landholding farmer families across India.",
      benefits: "Direct periodic financial installments transferred to Aadhaar-linked bank accounts (verify schedule on pmkisan.gov.in).",
      url: "https://pmkisan.gov.in/",
      source: "PM-KISAN Operational Guidelines Reference",
      verifiedDate: "2026-12-01",
      deadline: "Ongoing registration; e-KYC required",
      keywords: "farmer kisan rythu agriculture land crop income support",
      criteria: [
        { field: "occupation", label: "Occupation", expected: ["farmer"], prompt: "Is farming your primary occupation?", options: ["farmer", "student", "unemployed", "salaried"] },
        { field: "land_holding", label: "Cultivable Land", expected: ["yes"], prompt: "Does your family hold cultivable agricultural land?", options: ["yes", "no"] },
        { field: "state", label: "State", expected: ["all"], prompt: "Which state is your farmland in?", options: ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Other"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "Mandatory for e-KYC", tip: "Complete OTP or biometric e-KYC." },
        { name: "Land Ownership Record (Patta / Passbook)", mandatory: true, why: "Proves cultivable landholding", tip: "Verify survey numbers match Aadhaar." },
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
      description: "Demonstration reference for monthly social security pension for elderly citizens aged 60+ from eligible BPL households.",
      benefits: "Monthly pension credited directly to bank/post office account (often topped up by state pensions).",
      url: "https://nsap.nic.in/",
      source: "NSAP Old Age Pension Reference",
      verifiedDate: "2026-11-22",
      deadline: "Open year-round",
      keywords: "senior citizen old age pension elderly 60+ retired vridha",
      criteria: [
        { field: "age_group", label: "Age Group", expected: ["60_plus"], prompt: "Are you 60 years of age or older?", options: ["18-25", "26-40", "41-59", "60_plus"] },
        { field: "income_category", label: "Household Category", expected: ["bpl", "below_1l"], prompt: "Is your household under BPL / below 1 Lakh?", options: ["bpl", "below_1l", "below_2.5l", "above_2.5l"] }
      ],
      documents: [
        { name: "Age Proof (Aadhaar / Voter ID)", mandatory: true, why: "Verifies age 60+", tip: "Ensure DOB is clearly printed." },
        { name: "BPL / Ration Card", mandatory: true, why: "Confirms priority household status", tip: "Carry photocopy & original." },
        { name: "Bank / Post Office Passbook", mandatory: true, why: "Monthly pension credit", tip: "Keep account active." }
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
      description: "Demonstration reference for free job matching, career counselling, and vocational skill linkages via NCS.",
      benefits: "Free verified job listings, career counselling, and apprenticeship/skill center referrals.",
      url: "https://www.ncs.gov.in/",
      source: "National Career Service Reference",
      verifiedDate: "2026-11-28",
      deadline: "Open year-round",
      keywords: "job employment career skill training apprenticeship udyogam rojgar",
      criteria: [
        { field: "age_group", label: "Age Group", expected: ["18-25", "26-40", "41-59"], prompt: "What is your age group?", options: ["under_18", "18-25", "26-40", "41-59", "60_plus"] },
        { field: "occupation", label: "Status", expected: ["unemployed", "student", "other"], prompt: "What is your current status?", options: ["unemployed", "student", "salaried", "other"] }
      ],
      documents: [
        { name: "Aadhaar / Valid Photo ID", mandatory: true, why: "Verified job seeker registration", tip: "Keep phone ready for OTP." },
        { name: "Educational Certificates", mandatory: true, why: "Validates qualifications", tip: "Keep marksheets scanned." }
      ],
      procedure: "1. Visit www.ncs.gov.in.\n2. Register as Job Seeker with Aadhaar/PAN.\n3. Add skills & apply to verified jobs or skill batches."
    },
    {
      id: 5,
      code: "SCH-HLT-001",
      title: "Ayushman Bharat – PM-JAY Health Assurance",
      category: "Health and Public Welfare",
      categorySlug: "health-and-public-welfare",
      state: "All India",
      audience: "Economically Vulnerable Families & Seniors 70+",
      description: "Demonstration reference for cashless hospitalization coverage at empanelled public and private hospitals.",
      benefits: "Cashless secondary & tertiary hospital treatment per published family norms.",
      url: "https://pmjay.gov.in/",
      source: "National Health Authority Reference",
      verifiedDate: "2026-12-03",
      deadline: "Ongoing enrollment",
      keywords: "health hospital medical insurance ayushman aarogya pmjay",
      criteria: [
        { field: "income_category", label: "Household Category", expected: ["bpl", "below_1l", "below_2.5l"], prompt: "Do you hold a BPL / Priority Ration Card?", options: ["bpl", "below_1l", "below_2.5l", "above_2.5l"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "e-KYC & digital Ayushman Card", tip: "Verify spelling matches Ration Card." },
        { name: "Ration Card / Family ID", mandatory: true, why: "Confirms household entitlement", tip: "Visit Ayushman Mitra or CSC." }
      ],
      procedure: "1. Check beneficiary status at beneficiary.nha.gov.in.\n2. Complete e-KYC and download Ayushman Card.\n3. Present at empanelled hospital."
    },
    {
      id: 6,
      code: "SCH-HSG-001",
      title: "Pradhan Mantri Awas Yojana (PMAY – Urban & Gramin)",
      category: "Housing Schemes",
      categorySlug: "housing-schemes",
      state: "All India",
      audience: "Families Without a Pucca House (EWS / LIG / Rural)",
      description: "Demonstration reference for affordable housing financial assistance/interest subsidy.",
      benefits: "Subsidy/assistance for pucca house construction subject to official housing survey norms.",
      url: "https://pmaymis.gov.in/",
      source: "PMAY Housing Reference",
      verifiedDate: "2026-11-12",
      deadline: "Verify municipal/panchayat window",
      keywords: "housing house home pucca awas pmay illu",
      criteria: [
        { field: "income_category", label: "Income Bracket", expected: ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l"], prompt: "What is your annual household income?", options: ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l", "above_5l"] }
      ],
      documents: [
        { name: "Aadhaar Cards of Family", mandatory: true, why: "Deduplication across India", tip: "Keep signed consent." },
        { name: "Income Certificate", mandatory: true, why: "EWS/LIG verification", tip: "Check current validity." },
        { name: "Land / Plot Proof", mandatory: true, why: "Beneficiary-Led Construction", tip: "Patta or house-site deed." }
      ],
      procedure: "1. Check Gramin (pmayg.nic.in) or Urban (pmaymis.gov.in).\n2. Verify survey listing.\n3. Submit Aadhaar, bank, and site documents."
    },
    {
      id: 7,
      code: "SCH-WMN-001",
      title: "Mission Shakti & Women Self-Help Livelihood Support",
      category: "Women Welfare",
      categorySlug: "women-welfare",
      state: "All India",
      audience: "Women, SHG Members & Women Entrepreneurs",
      description: "Demonstration reference for women empowerment, SHG revolving credit linkage, and skill support.",
      benefits: "SHG livelihood credit linkage, skill training, and enterprise support.",
      url: "https://wcd.nic.in/",
      source: "Mission Shakti WCD Reference",
      verifiedDate: "2026-11-25",
      deadline: "Ongoing via local SHGs",
      keywords: "women mahila shakti shg livelihood entrepreneur girl",
      criteria: [
        { field: "age_group", label: "Age Group", expected: ["18-25", "26-40", "41-59", "60_plus"], prompt: "Are you 18 years or older?", options: ["under_18", "18-25", "26-40", "41-59", "60_plus"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "Identity & bank KYC", tip: "Link mobile number." },
        { name: "Bank Passbook", mandatory: true, why: "SHG / enterprise credit", tip: "Active savings account." }
      ],
      procedure: "1. Connect with local Anganwadi / Livelihood Mission.\n2. Join or verify Women SHG.\n3. Apply for skill/credit support."
    },
    {
      id: 8,
      code: "SCH-EDU-002",
      title: "AICTE Pragati Scholarship for Girl Students",
      category: "Education Assistance",
      categorySlug: "education-assistance",
      state: "All India",
      audience: "Girl Students in Technical Degree / Diploma",
      description: "Demonstration reference for girl students pursuing AICTE-approved technical degree (B.Tech) or diploma programs.",
      benefits: "Annual financial support toward tuition and academic equipment per AICTE norms.",
      url: "https://www.aicte-india.org/schemes/students-development-schemes",
      source: "AICTE Pragati Reference",
      verifiedDate: "2026-11-10",
      deadline: "Verify active cycle on NSP",
      keywords: "girl student technical btech diploma aicte pragati education",
      criteria: [
        { field: "student_status", label: "Enrollment", expected: ["enrolled"], prompt: "Are you enrolled in an AICTE-approved course?", options: ["enrolled", "not_enrolled"] },
        { field: "education_level", label: "Course", expected: ["diploma", "btech", "undergraduate"], prompt: "Are you pursuing Diploma or B.Tech?", options: ["diploma", "btech", "undergraduate"] }
      ],
      documents: [
        { name: "Aadhaar Card", mandatory: true, why: "DBT identity check", tip: "Match college record spelling." },
        { name: "AICTE Admission / Bonafide Letter", mandatory: true, why: "Verifies technical admission", tip: "Include institutional code." },
        { name: "Income Certificate", mandatory: true, why: "Verifies family income ceiling", tip: "Issued by revenue authority." }
      ],
      procedure: "1. Apply via National Scholarship Portal under AICTE.\n2. Upload admission letter and income proof.\n3. Complete institute verification."
    }
  ];

  function getSchemes() {
    const extra = JSON.parse(localStorage.getItem("jm_admin_schemes") || "[]");
    return [...DEFAULT_SCHEMES, ...extra.filter((s) => s.approved)];
  }
  function getSavedIds() {
    return JSON.parse(localStorage.getItem("jm_saved") || "[]");
  }
  function setSavedIds(ids) {
    localStorage.setItem("jm_saved", JSON.stringify(ids));
  }
  function getLang() {
    return localStorage.getItem("afc_lang") || "en";
  }

  let currentPage = "home";
  let activeSchemeId = 1;
  let chatState = { convId: Date.now(), lang: getLang(), schemeId: null, profile: {}, asked: [], messages: [] };

  function esc(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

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
    if (page === "admin") renderAdmin();
  }
  window.JMNav = showPage;

  function renderPopular() {
    const el = document.getElementById("homePopularGrid");
    if (!el) return;
    el.innerHTML = getSchemes().slice(0, 6).map((s) => `
      <article class="card" style="display:flex; flex-direction:column; justify-content:space-between; gap:12px;">
        <div>
          <div style="display:flex; justify-content:space-between; gap:6px; margin-bottom:8px;">
            <span class="badge badge-teal">${esc(s.category)}</span>
            <span class="badge badge-yellow">Demo Reference</span>
          </div>
          <h3 style="margin:0 0 6px; font-size:1.05rem;">${esc(s.title)}</h3>
          <p style="margin:0; font-size:0.88rem; color:var(--text-muted);">${esc(s.description.slice(0, 125))}...</p>
        </div>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-sm btn-primary" onclick="JMNav('scheme-detail', ${s.id})">Details</button>
          <button class="btn btn-sm btn-outline" onclick="JMNav('eligibility', ${s.id})">Eligibility</button>
        </div>
      </article>
    `).join("");
  }

  window.renderSchemesGrid = function () {
    const q = (document.getElementById("sQuery")?.value || "").toLowerCase().trim();
    const cat = document.getElementById("sCat")?.value || "";
    const saved = getSavedIds();
    const list = getSchemes().filter((s) => {
      if (cat && s.categorySlug !== cat) return false;
      if (!q) return true;
      const hay = `${s.title} ${s.description} ${s.keywords} ${s.category} ${s.audience}`.toLowerCase();
      return q.split(/\s+/).some((w) => w.length > 2 && hay.includes(w));
    });
    const grid = document.getElementById("schemesGridStatic");
    document.getElementById("schemesCountStatic").textContent = `Showing ${list.length} verified reference scheme(s)`;
    grid.innerHTML = list.length ? list.map((s) => `
      <article class="card" style="display:flex; flex-direction:column; justify-content:space-between; gap:10px;">
        <div>
          <div style="display:flex; justify-content:space-between; gap:6px; margin-bottom:8px;">
            <span class="badge badge-teal">${esc(s.category)}</span>
            <span class="badge badge-yellow">Demo Reference</span>
          </div>
          <h3 style="margin:0 0 6px; font-size:1.05rem;">${esc(s.title)}</h3>
          <p style="margin:0; font-size:0.88rem; color:var(--text-muted);">${esc(s.description)}</p>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button class="btn btn-sm btn-primary" onclick="JMNav('scheme-detail', ${s.id})">Details</button>
          <button class="btn btn-sm btn-outline" onclick="JMNav('eligibility', ${s.id})">Eligibility</button>
          <button class="btn btn-sm btn-outline" onclick="toggleSaveStatic(${s.id})">${saved.includes(s.id) ? "★ Saved" : "☆ Save"}</button>
        </div>
      </article>
    `).join("") : `<div class="card">No approved scheme matched your search.</div>`;
  };

  window.toggleSaveStatic = function (id) {
    const saved = getSavedIds();
    const idx = saved.indexOf(id);
    if (idx >= 0) saved.splice(idx, 1); else saved.push(id);
    setSavedIds(saved);
    if (currentPage === "schemes") renderSchemesGrid();
    if (currentPage === "saved") renderSaved();
    AFC.showToast(idx >= 0 ? "Removed from saved schemes." : "Saved to your favourites.");
  };

  function renderSchemeDetail(id) {
    const s = getSchemes().find((x) => x.id === id) || getSchemes()[0];
    activeSchemeId = s.id;
    document.getElementById("schemeDetailContainer").innerHTML = `
      <div class="card" style="margin-bottom:18px;">
        <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px;">
          <div>
            <span class="badge badge-teal">${esc(s.category)}</span>
            <span class="badge badge-green">Admin Approved (${esc(s.verifiedDate)})</span>
            <span class="badge badge-yellow">Demonstration Reference</span>
            <h1 style="margin:8px 0 4px;">${esc(s.title)}</h1>
            <p style="margin:0; color:var(--text-muted);">${esc(s.code)} • ${esc(s.state)} • ${esc(s.audience)}</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:start;">
            <button class="btn btn-primary" onclick="JMNav('eligibility', ${s.id})">Check Eligibility</button>
            <button class="btn btn-secondary" onclick="JMNav('checklist', ${s.id})">Checklist</button>
            <button class="btn btn-accent" onclick="JMNav('apply', ${s.id})">Apply Guide</button>
          </div>
        </div>
      </div>
      <div class="grid grid-2">
        <div class="card">
          <h3>Description &amp; Benefits</h3>
          <p>${esc(s.description)}</p>
          <p><strong>Benefits:</strong> ${esc(s.benefits)}</p>
          <p><strong>Source:</strong> ${esc(s.source)}<br><strong>Portal:</strong> <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.url)} ↗</a></p>
        </div>
        <div class="card">
          <h3>Required Documents</h3>
          <ul>${s.documents.map((d) => `<li><strong>${esc(d.name)}</strong> — ${esc(d.why)}</li>`).join("")}</ul>
          <h3>Application Procedure</h3>
          <pre style="white-space:pre-wrap; font-family:inherit;">${esc(s.procedure)}</pre>
        </div>
      </div>
    `;
  }

  // Assistant NLP (offline GitHub Pages grounded engine)
  const PHRASES = {
    en: { state: "Which state are you studying or residing in?", income: "What is your approximate annual family income bracket?", land: "Does your family hold cultivable agricultural land (Yes/No)?", age: "Which age group are you in (e.g., 18-25 or 60+)?", noise: "Low audio clarity detected. Please edit or repeat clearly.", unrelated: "I am JanMitra AI, focused strictly on Indian government schemes, eligibility, and document guidance.", unsupported: "No administrator-approved scheme matched that request. I never invent official schemes. Please browse verified schemes or request human help." },
    te: { state: "మీరు ఏ రాష్ట్రంలో చదువుతున్నారు లేదా నివసిస్తున్నారు?", income: "మీ కుటుంబ వార్షిక ఆదాయం ఎంత ఉంటుంది?", land: "మీ కుటుంబానికి వ్యవసాయ భూమి ఉందా? (అవును / కాదు)", age: "మీ వయస్సు వర్గం ఏమిటి?", noise: "వాయిస్‌లో శబ్దం ఎక్కువగా ఉంది. దయచేసి సరిచేసి పంపండి.", unrelated: "నేను JanMitra AI సహాయకుడిని. ప్రభుత్వ పథకాల గురించి మాత్రమే సహాయం చేయగలను.", unsupported: "ఆ పథకం గురించి అడ్మిన్ ఆమోదించిన సమాచారం లేదు." },
    hi: { state: "आप किस राज्य में पढ़ाई या निवास कर रहे हैं?", income: "आपके परिवार की वार्षिक आय कितनी है?", land: "क्या आपके परिवार के पास कृषि भूमि है?", age: "आपकी आयु वर्ग क्या है?", noise: "आवाज़ में शोर पाया गया। कृपया टेक्स्ट सुधारें।", unrelated: "मैं JanMitra AI हूँ और केवल सरकारी योजनाओं में मदद करता हूँ।", unsupported: "इस विषय पर कोई स्वीकृत सरकारी योजना नहीं मिली।" }
  };
  function pText(lang, key) { return (PHRASES[lang] || PHRASES.en)[key] || PHRASES.en[key]; }

  window.sendStaticChat = function (overrideText, conf = 1.0) {
    const inp = document.getElementById("staticChatInput");
    const text = (overrideText !== undefined ? overrideText : inp.value).trim();
    if (!text) return;
    if (overrideText === undefined) inp.value = "";
    const low = text.toLowerCase();

    appendStaticMsg("user", esc(text));
    chatState.messages.push({ sender: "user", text });

    // Language switch detection
    if (low.includes("english")) chatState.lang = "en";
    else if (low.includes("telugu")) chatState.lang = "te";
    else if (low.includes("hindi")) chatState.lang = "hi";

    let reply = "";
    if (conf < 0.65 || low.includes("[noise]") || low.includes("???")) {
      reply = pText(chatState.lang, "noise");
    } else if (["cricket", "ipl", "movie", "recipe", "weather"].some((w) => low.includes(w))) {
      reply = pText(chatState.lang, "unrelated");
    } else {
      // Extract context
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
      if (low.includes("60") || low.includes("senior") || low.includes("old age")) chatState.profile.age_group = "60_plus";

      let scheme = getSchemes().find((s) => s.id === chatState.schemeId);
      if (!scheme) {
        scheme = getSchemes().find((s) => s.keywords.split(" ").some((k) => low.includes(k)));
      }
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
          reply = `**${scheme.title}** appears to be a **Potential match** based on your shared details (informational guidance only — NOT an official government decision).\n\n**Required Documents:** ${docs}.\n\nSource: ${scheme.source} (${scheme.url})`;
        }
      }
    }

    chatState.messages.push({ sender: "assistant", text: reply });
    saveConvHistory();
    appendStaticMsg("assistant", AFC.formatMarkdownLite(reply));
    if (document.getElementById("staticAutoSpeak")?.checked) AFCVoice.speak(reply, chatState.lang);
    renderChatContextBox();
  };

  function appendStaticMsg(sender, html) {
    const box = document.getElementById("staticChatMessages");
    const div = document.createElement("div");
    div.className = `msg ${sender === "user" ? "msg-user" : "msg-bot"}`;
    div.innerHTML = html;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  function renderChatContextBox() {
    const p = chatState.profile;
    document.getElementById("staticContextBox").innerHTML = Object.keys(p).length
      ? Object.entries(p).map(([k, v]) => `<div><strong>${esc(k)}:</strong> ${esc(v)}</div>`).join("")
      : "No attributes captured yet.";
    if (chatState.schemeId) {
      const s = getSchemes().find((x) => x.id === chatState.schemeId);
      if (s) {
        document.getElementById("staticActiveSchemeBox").style.display = "block";
        document.getElementById("staticActiveSchemeTitle").textContent = s.title;
        document.getElementById("staticActiveSchemeBtns").innerHTML = `
          <button class="btn btn-sm btn-primary" onclick="JMNav('eligibility', ${s.id})">Eligibility</button>
          <button class="btn btn-sm btn-secondary" onclick="JMNav('checklist', ${s.id})">Checklist</button>
          <button class="btn btn-sm btn-accent" onclick="JMNav('apply', ${s.id})">Apply Guide</button>
        `;
      }
    }
  }

  function saveConvHistory() {
    const all = JSON.parse(localStorage.getItem("jm_convs") || "[]").filter((c) => c.convId !== chatState.convId);
    all.unshift({ ...chatState });
    localStorage.setItem("jm_convs", JSON.stringify(all.slice(0, 10)));
  }

  window.switchStaticLang = function (code) {
    chatState.lang = code;
    AFC.setLang(code);
    document.querySelectorAll(".static-lang-pill").forEach((b) => {
      b.classList.toggle("btn-primary", b.dataset.lang === code);
      b.classList.toggle("btn-outline", b.dataset.lang !== code);
    });
  };

  window.toggleStaticMic = function () {
    const mic = document.getElementById("staticMicBtn");
    if (AFCVoice.isRecording) { AFCVoice.stopListening(); mic.classList.remove("recording"); return; }
    mic.classList.add("recording");
    AFCVoice.startListening({
      langCode: chatState.lang,
      onStatus: (st) => { if (st === "idle") mic.classList.remove("recording"); },
      onResult: ({ transcript }) => { document.getElementById("staticChatInput").value = transcript; },
      onError: (msg) => { mic.classList.remove("recording"); AFC.showToast(msg, true); },
      onNoiseLevel: (pct) => { document.getElementById("staticNoiseBar").style.width = `${pct}%`; }
    });
  };

  // Eligibility Form
  window.renderEligibilityForm = function (schemeId) {
    const sel = document.getElementById("eligSchemeSelStatic");
    if (!sel.options.length) {
      sel.innerHTML = getSchemes().map((s) => `<option value="${s.id}">${esc(s.title)}</option>`).join("");
    }
    if (schemeId) sel.value = String(schemeId);
    const s = getSchemes().find((x) => x.id === Number(sel.value)) || getSchemes()[0];
    document.getElementById("eligQuestionsStatic").innerHTML = s.criteria.map((c) => `
      <div class="form-group">
        <label class="form-label">${esc(c.prompt)}</label>
        <select class="form-control elig-q-static" data-field="${esc(c.field)}">
          <option value="">-- Select --</option>
          ${c.options.map((o) => `<option value="${esc(o)}">${esc(o.replace(/_/g, " "))}</option>`).join("")}
        </select>
      </div>
    `).join("");
  };

  window.evaluateStaticEligibility = function (e) {
    e.preventDefault();
    const sid = Number(document.getElementById("eligSchemeSelStatic").value);
    const s = getSchemes().find((x) => x.id === sid);
    const prof = {};
    document.querySelectorAll(".elig-q-static").forEach((el) => { if (el.value) prof[el.dataset.field] = el.value; });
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
        <button class="btn btn-sm btn-secondary" onclick="JMNav('checklist', ${s.id})">Open Document Checklist</button>
        <button class="btn btn-sm btn-outline" onclick="window.print()">Print / Save PDF</button>
      </div>
    `;
  };

  // Document Checklist
  window.renderChecklist = function (schemeId) {
    const sel = document.getElementById("chkSchemeSelStatic");
    if (!sel.options.length) {
      sel.innerHTML = getSchemes().map((s) => `<option value="${s.id}">${esc(s.title)}</option>`).join("");
    }
    if (schemeId) sel.value = String(schemeId);
    const s = getSchemes().find((x) => x.id === Number(sel.value)) || getSchemes()[0];
    const savedState = JSON.parse(localStorage.getItem("jm_chk_" + s.id) || "{}");
    document.getElementById("chkBodyStatic").innerHTML = s.documents.map((d, idx) => {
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

  window.saveChkStatus = function (sid, docName, val) {
    const st = JSON.parse(localStorage.getItem("jm_chk_" + sid) || "{}");
    st[docName] = val;
    localStorage.setItem("jm_chk_" + sid, JSON.stringify(st));
    AFC.showToast("Checklist updated.");
  };

  function renderApplyGuide(id) {
    const s = getSchemes().find((x) => x.id === id) || getSchemes()[0];
    document.getElementById("applyGuideContainer").innerHTML = `
      <div class="card">
        <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; margin-bottom:14px;">
          <h2 style="margin:0;">${esc(s.title)}</h2>
          <div style="display:flex; gap:8px;">
            <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">Open Official Portal ↗</a>
            <button class="btn btn-outline" onclick="window.print()">Print / Save Guide PDF</button>
          </div>
        </div>
        <p><strong>1. Introduction:</strong> ${esc(s.description)}</p>
        <p><strong>2. Official Portal:</strong> <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.url)}</a></p>
        <p><strong>3. Required Documents:</strong> ${s.documents.map((d) => esc(d.name)).join(", ")}</p>
        <p><strong>4. Application Process:</strong></p>
        <pre style="white-space:pre-wrap; font-family:inherit; background:var(--surface-alt); padding:12px; border-radius:8px;">${esc(s.procedure)}</pre>
        <div class="alert alert-warn">Preparation Summary Only — JanMitra AI does not submit official government applications on your behalf.</div>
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
      : "<p>No conversations yet.</p>";
  }

  function renderSaved() {
    const saved = getSavedIds();
    const list = getSchemes().filter((s) => saved.includes(s.id));
    document.getElementById("savedGridStatic").innerHTML = list.length
      ? list.map((s) => `<div class="card"><h3>${esc(s.title)}</h3><button class="btn btn-sm btn-primary" onclick="JMNav('scheme-detail', ${s.id})">Open</button> <button class="btn btn-sm btn-outline" onclick="toggleSaveStatic(${s.id})">Remove</button></div>`).join("")
      : `<div class="card">No saved schemes yet. Explore schemes to bookmark them.</div>`;
  }

  function renderAdmin() {
    const isAdmin = localStorage.getItem("jm_demo_admin") === "1";
    document.getElementById("adminGateStatic").style.display = isAdmin ? "none" : "block";
    document.getElementById("adminPanelStatic").style.display = isAdmin ? "block" : "none";
  }

  window.loginDemoAdmin = function (e) {
    e.preventDefault();
    const em = document.getElementById("admEmail").value.trim();
    const pw = document.getElementById("admPass").value;
    if (em === "admin@aiforcitizen.gov.demo" && pw === "Admin@12345") {
      localStorage.setItem("jm_demo_admin", "1");
      renderAdmin();
      AFC.showToast("Authorized as Demo Admin.");
    } else {
      AFC.showToast("Access denied: invalid admin credentials.", true);
    }
  };

  document.addEventListener("DOMContentLoaded", () => {
    const langSel = document.getElementById("globalLangSelect");
    if (langSel) {
      langSel.innerHTML = LANGUAGES.map((l) => `<option value="${l.code}">${l.native} (${l.name})</option>`).join("");
      langSel.value = getLang();
    }
    const pills = document.getElementById("staticLangPills");
    if (pills) {
      pills.innerHTML = LANGUAGES.map((l) => `<button type="button" class="btn btn-sm static-lang-pill ${l.code === getLang() ? 'btn-primary' : 'btn-outline'}" data-lang="${l.code}" onclick="switchStaticLang('${l.code}')">${l.native}</button>`).join("");
    }
    renderPopular();
    showPage("home");
  });
})();
