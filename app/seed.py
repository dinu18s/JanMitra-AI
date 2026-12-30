import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models import (
    Administrator,
    ApprovedInformationSource,
    EligibilityCriterion,
    GovernmentScheme,
    Notification,
    RequiredDocument,
    SchemeCategory,
    SupportedLanguage,
    User,
)
from app.security import encrypt_sensitive, hash_password


LANGUAGES_DATA = [
    ("en", "English", "English", "en-IN", True),
    ("te", "Telugu", "తెలుగు", "te-IN", True),
    ("hi", "Hindi", "हिन्दी", "hi-IN", True),
    ("ta", "Tamil", "தமிழ்", "ta-IN", True),
    ("kn", "Kannada", "ಕನ್ನಡ", "kn-IN", True),
    ("ml", "Malayalam", "മലയാളം", "ml-IN", True),
    ("mr", "Marathi", "मराठी", "mr-IN", True),
    ("bn", "Bengali", "বাংলা", "bn-IN", True),
]

CATEGORIES_DATA = [
    ("Student Scholarships", "student-scholarships", "Financial aid, tuition support, and merit/means scholarships for school and college students.", "graduation-cap", 1),
    ("Farmer Welfare", "farmer-welfare", "Income support, crop insurance, soil health, and agricultural credit assistance for farmers.", "sprout", 2),
    ("Senior Citizen Pensions", "senior-citizen-pensions", "Monthly pension, healthcare, and social security schemes for elderly citizens.", "heart-handshake", 3),
    ("Women Welfare", "women-welfare", "Financial empowerment, entrepreneurship, maternal support, and self-help group initiatives.", "users", 4),
    ("Employment Schemes", "employment-schemes", "Skill development, career portals, apprenticeship, and self-employment credit programs.", "briefcase", 5),
    ("Education Assistance", "education-assistance", "Digital learning, technical education aid, hostel support, and student skill grants.", "book-open", 6),
    ("Health and Public Welfare", "health-and-public-welfare", "Public health insurance, cashless hospitalization, and essential welfare coverage.", "heart-pulse", 7),
    ("Housing Schemes", "housing-schemes", "Affordable urban and rural housing subsidies and pucca house construction assistance.", "home", 8),
]


def seed_database(db: Session):
    # Skip if already seeded
    if db.query(SchemeCategory).count() > 0:
        return

    now = datetime.now(timezone.utc)

    # 1. Seed Supported Languages
    for code, name, native_name, locale, enabled in LANGUAGES_DATA:
        db.add(SupportedLanguage(
            code=code, name=name, native_name=native_name, voice_locale=locale, is_enabled=enabled
        ))

    # 2. Seed Users & Administrator
    admin_user = User(
        full_name="Meera Krishnan (Admin)",
        email="admin@aiforcitizen.gov.demo",
        phone_encrypted=encrypt_sensitive("+91-9800000001"),
        password_hash=hash_password("Admin@12345"),
        preferred_language="en",
        state="Telangana",
        district="Hyderabad",
        occupation="Administrator",
        consent_given=True,
        consent_timestamp=now,
        role="admin",
    )
    citizen_user = User(
        full_name="Ramesh Kumar",
        email="citizen@example.com",
        phone_encrypted=encrypt_sensitive("+91-9876543210"),
        password_hash=hash_password("Citizen@123"),
        preferred_language="te",
        state="Telangana",
        district="Warangal",
        occupation="Student",
        education_level="Undergraduate (B.Tech)",
        age_group="18-25",
        income_category_encrypted=encrypt_sensitive("Below 2.5 Lakh"),
        consent_given=True,
        consent_timestamp=now,
        role="citizen",
    )
    db.add_all([admin_user, citizen_user])
    db.flush()

    admin_record = Administrator(
        user_id=admin_user.id,
        department="Ministry of Citizen Digital Access (Demo)",
        admin_level="super_verifier",
        can_approve_sources=True,
    )
    db.add(admin_record)
    db.flush()

    # 3. Seed Categories
    cat_map: dict[str, SchemeCategory] = {}
    for name, slug, desc, icon, order in CATEGORIES_DATA:
        cat = SchemeCategory(name=name, slug=slug, description=desc, icon=icon, display_order=order)
        db.add(cat)
        cat_map[slug] = cat
    db.flush()

    # 4. Seed Approved Information Sources (+1 unapproved pending source)
    sources_spec = [
        ("nsp_portal", "National Scholarship Portal (NSP) Reference Guidelines", "official_portal", "Ministry of Electronics & IT / NSP (Demo Reference)", "https://scholarships.gov.in/", "approved", True, "NSP central and state post-matric scholarship guidelines for undergraduate, B.Tech, and higher education students. Requires valid Aadhaar, income certificate, bonafide study certificate, and Aadhaar-seeded bank account."),
        ("pmkisan_portal", "PM-KISAN Operational Guidelines Reference", "official_portal", "Dept. of Agriculture & Farmers Welfare (Demo Reference)", "https://pmkisan.gov.in/", "approved", True, "Pradhan Mantri Kisan Samman Nidhi provides income support to eligible landholding farmer families subject to exclusion criteria and e-KYC verification."),
        ("fasalbima_portal", "Pradhan Mantri Fasal Bima Yojana (PMFBY) Reference", "official_portal", "Ministry of Agriculture (Demo Reference)", "https://pmfby.gov.in/", "approved", True, "Crop insurance coverage against natural calamities, pests, and crop failure for notified crops with subsidized farmer premium."),
        ("nsap_portal", "NSAP Indira Gandhi National Old Age Pension Reference", "official_portal", "Ministry of Rural Development (Demo Reference)", "https://nsap.nic.in/", "approved", True, "Monthly social assistance pension for senior citizens aged 60 years and above belonging to BPL households as per published state/central norms."),
        ("ncs_portal", "National Career Service & Skill India Reference", "official_portal", "Ministry of Labour & Employment (Demo Reference)", "https://www.ncs.gov.in/", "approved", True, "Free job matching, career counselling, skill training linkages, and apprenticeship discovery for job seekers and youth."),
        ("pmjay_portal", "Ayushman Bharat PM-JAY Health Assurance Reference", "official_portal", "National Health Authority (Demo Reference)", "https://pmjay.gov.in/", "approved", True, "Cashless secondary and tertiary hospitalization coverage for eligible economically vulnerable families based on SECC/state eligibility lists."),
        ("pmay_portal", "Pradhan Mantri Awas Yojana (PMAY) Housing Reference", "official_portal", "Ministry of Housing & Urban Affairs / Rural Dev (Demo Reference)", "https://pmaymis.gov.in/", "approved", True, "Housing assistance for eligible families without a pucca house under EWS/LIG/rural beneficiary categories."),
        ("wcd_shakti", "Mission Shakti & Women Self-Help Empowerment Reference", "official_portal", "Ministry of Women & Child Development (Demo Reference)", "https://wcd.nic.in/", "approved", True, "Capacity building, SHG credit linkage, and livelihood support programs for women entrepreneurs and rural self-help groups."),
        ("aicte_pragati", "AICTE Pragati Scholarship for Girl Students Reference", "official_portal", "AICTE India (Demo Reference)", "https://www.aicte-india.org/schemes/students-development-schemes", "approved", True, "Scholarship support for girl students admitted to AICTE-approved technical degree or diploma programs like B.Tech."),
        ("pending_draft_src", "Unverified Draft Circular (Pending Approval)", "uploaded_document", "Draft Submission - Unverified", "https://example.gov.in/draft", "pending", True, "This draft source has NOT been approved by an administrator yet and must NEVER be surfaced by the AI assistant."),
    ]

    src_map: dict[str, ApprovedInformationSource] = {}
    for key, title, stype, pub, url, status_val, is_demo, text in sources_spec:
        src = ApprovedInformationSource(
            title=title,
            source_type=stype,
            publisher=pub,
            source_url=url,
            extracted_text=text,
            approval_status=status_val,
            approved_by=admin_record.id if status_val == "approved" else None,
            approved_at=now if status_val == "approved" else None,
            is_sample_demo=is_demo,
        )
        db.add(src)
        src_map[key] = src
    db.flush()

    # 5. Seed Government Schemes (10 approved across all 8 categories + 1 pending)
    schemes_spec = [
        {
            "code": "SCH-EDU-001",
            "title": "Post-Matric Scholarship for Higher & Technical Education",
            "slug": "post-matric-scholarship-higher-technical",
            "category": "student-scholarships",
            "state": "All India (State-implemented via NSP)",
            "audience": "Students (Undergraduate / B.Tech / Diploma / PG)",
            "description": "Demonstration reference profile for central & state-linked Post-Matric Scholarships supporting college, B.Tech, polytechnic, and postgraduate students from eligible low- and middle-income families.",
            "benefits": "Tuition fee reimbursement and annual academic/maintenance allowance (exact quantum varies by state portal and course category — verify on official portal).",
            "procedure": "1. Register on the National Scholarship Portal (NSP) or your State e-Pass / Scholarship portal.\n2. Complete One-Time Registration (OTR) with Aadhaar e-KYC.\n3. Fill academic, institution, and family income details.\n4. Upload scanned documents and submit before the verified cycle deadline.\n5. Track institute verification and DBT bank credit status.",
            "prep": "Keep your Aadhaar-seeded active bank account, current academic year Bonafide/Study Certificate from your college principal, and valid Income Certificate issued by Tehsildar/MRO ready before starting.",
            "important": "Demonstration/Sample reference guidance. Always confirm exact income ceilings, caste/category rules, and state portal deadlines on scholarships.gov.in or your state portal.",
            "url": "https://scholarships.gov.in/",
            "deadline": "Annual academic window (typically Oct–Dec; check NSP for verified active dates)",
            "deadline_verified": False,
            "source": "nsp_portal",
            "verified_date": "2026-11-15",
            "status": "approved",
            "popularity": 98,
            "keywords": "scholarship btech engineering degree college student tuition fee aid post matric nsp telangana andhra pradesh financial assistance vidyarthi",
            "criteria": [
                ("student_status", "Current Student Status", "eq", "enrolled", "Are you currently enrolled in a recognized school or college course?", ["enrolled", "not_enrolled"], True, "Must be actively enrolled in a post-matric or higher/technical education program."),
                ("education_level", "Education Level", "in", "intermediate,diploma,undergraduate,btech,postgraduate", "What is your current education level or course (e.g., B.Tech, Degree, Diploma, Intermediate)?", ["intermediate", "diploma", "undergraduate", "btech", "postgraduate", "school"], True, "Applicable to post-matric courses including Intermediate, Diploma, Undergraduate/B.Tech, and Postgraduate studies."),
                ("state", "State / UT of Study", "any", "all", "Which state or union territory are you studying in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "State information identifies whether you apply through central NSP or a dedicated state scholarship portal."),
                ("income_category", "Annual Family Income Category", "in", "below_1l,below_2.5l,2.5l_to_5l", "What is your approximate annual family income bracket?", ["below_1l", "below_2.5l", "2.5l_to_5l", "above_5l"], True, "Most post-matric scholarship tracks require family income below published state/central ceilings (commonly up to Rs. 2.5 Lakh; varies by category)."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Verifies student identity and enables Direct Benefit Transfer (DBT) authentication.", "A 12-digit unique identity card issued by UIDAI.", "Ensure mobile number is linked to Aadhaar for OTP e-KYC.", False),
                ("Income Certificate", True, "Confirms household annual income falls within published scholarship limits.", "Official certificate issued by local revenue authority (Tehsildar/MRO/e-Seva).", "Ensure it is valid for the current financial year.", True),
                ("Study / Bonafide Certificate", True, "Proves active enrollment in the current academic year and course (e.g., B.Tech 2nd year).", "Signed certificate from your college/university principal or registrar.", "Obtain on official college letterhead with admission/roll number.", False),
                ("Previous Year Marksheet", True, "Confirms academic progression and minimum attendance/pass criteria.", "Official marks memo from previous semester or annual exam.", "Keep clear scanned PDF of all semesters completed so far.", False),
                ("Bank Account Passbook (Aadhaar-seeded)", True, "Scholarship funds are credited directly via DBT to the student's bank account.", "First page of active savings account showing IFSC and account number.", "Verify with your bank that NPCI/Aadhaar seeding is active.", True),
            ],
        },
        {
            "code": "SCH-EDU-002",
            "title": "AICTE Pragati Scholarship Scheme for Girl Students",
            "slug": "aicte-pragati-scholarship-girl-students",
            "category": "education-assistance",
            "state": "All India",
            "audience": "Girl Students in Technical Degree/Diploma (B.Tech / Polytechnic)",
            "description": "Demonstration reference for technical education assistance empowering meritorious girl students pursuing AICTE-approved technical degree (B.Tech/B.E.) or diploma courses.",
            "benefits": "Annual financial support toward tuition, books, and equipment as per published AICTE guidelines (verify current annual amount on official portal).",
            "procedure": "1. Apply online through the National Scholarship Portal (NSP) under AICTE schemes.\n2. Upload admission letter, fee receipt, and parent income declaration.\n3. Verify institutional approval on NSP.",
            "prep": "Confirm your college and technical branch carry AICTE approval and keep your first-year/lateral-entry admission letter ready.",
            "important": "Demonstration/Sample reference data. Maximum two girl children per family rule and income limits apply per official AICTE circular.",
            "url": "https://www.aicte-india.org/schemes/students-development-schemes",
            "deadline": "Verify active cycle on scholarships.gov.in",
            "deadline_verified": False,
            "source": "aicte_pragati",
            "verified_date": "2026-11-10",
            "status": "approved",
            "popularity": 84,
            "keywords": "girl student women engineering btech diploma aicte pragati education assistance scholarship",
            "criteria": [
                ("student_status", "Technical Course Enrollment", "eq", "enrolled", "Are you enrolled in an AICTE-approved technical degree or diploma?", ["enrolled", "not_enrolled"], True, "Must be admitted to an AICTE-approved technical institution."),
                ("education_level", "Course Level", "in", "diploma,btech,undergraduate", "Are you pursuing a Diploma or B.Tech/Undergraduate technical degree?", ["diploma", "btech", "undergraduate", "postgraduate"], True, "Covers technical Diploma and Degree (B.Tech/B.E.) programs."),
                ("income_category", "Annual Family Income", "in", "below_1l,below_2.5l,2.5l_to_5l,5l_to_8l", "What is your annual family income bracket?", ["below_1l", "below_2.5l", "2.5l_to_5l", "5l_to_8l", "above_8l"], True, "Published family income ceiling is typically up to Rs. 8 Lakh per annum."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Identity and DBT verification.", "UIDAI Aadhaar card.", "Check name spelling matches college records.", False),
                ("AICTE Institution Admission / Bonafide Letter", True, "Confirms admission to an eligible technical program.", "Official admission or bonafide certificate.", "Include AICTE institutional code if requested.", False),
                ("Income Certificate", True, "Verifies annual household income eligibility.", "Revenue authority income certificate.", "Must be issued by competent state authority.", True),
                ("Bank Passbook Copy", True, "Direct transfer of scholarship funds.", "Student savings bank account passbook.", "Ensure Aadhaar-NPCI mapping is enabled.", False),
            ],
        },
        {
            "code": "SCH-FRM-001",
            "title": "PM-KISAN Samman Nidhi (Farmer Income Support)",
            "slug": "pm-kisan-samman-nidhi",
            "category": "farmer-welfare",
            "state": "All India",
            "audience": "Small & Marginal Landholding Farmers",
            "description": "Demonstration reference for the central income support scheme providing periodic financial assistance to eligible cultivable landholding farmer families across India.",
            "benefits": "Direct financial income support in periodic installments transferred directly to Aadhaar-linked bank accounts (verify exact current installment schedule on pmkisan.gov.in).",
            "procedure": "1. Visit pmkisan.gov.in or your nearest Common Service Centre (CSC) / Village Agriculture Officer.\n2. Select 'New Farmer Registration' and enter Aadhaar & mobile number.\n3. Provide land record (Khata/Patta/Pattadar Passbook) details.\n4. Complete mandatory e-KYC and land seeding verification.",
            "prep": "Keep land ownership documents (RoR / Pattadar Passbook), Aadhaar card linked to mobile number, and Aadhaar-seeded bank passbook ready.",
            "important": "Demonstration/Sample reference data. Institutional landholders, income tax payers, and certain higher-income categories are excluded per official PM-KISAN guidelines.",
            "url": "https://pmkisan.gov.in/",
            "deadline": "Ongoing registration; e-KYC required before each installment cycle",
            "deadline_verified": True,
            "source": "pmkisan_portal",
            "verified_date": "2026-12-01",
            "status": "approved",
            "popularity": 96,
            "keywords": "farmer agriculture kisan rythu vivasayi land income support pmkisan crop farming",
            "criteria": [
                ("occupation", "Occupation", "eq", "farmer", "Is farming/agriculture your primary occupation?", ["farmer", "student", "salaried", "business", "senior_retired", "unemployed"], True, "Intended for landholding farmer families engaged in agriculture."),
                ("land_holding", "Cultivable Land Ownership", "eq", "yes", "Does your family hold cultivable agricultural land in official land records?", ["yes", "no"], True, "Cultivable landholding recorded in state land records is required."),
                ("state", "State / UT", "any", "all", "Which state are you farming in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "State revenue records are used for land seeding verification."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Mandatory for e-KYC and beneficiary deduplication.", "UIDAI 12-digit identity card.", "Complete OTP or biometric e-KYC at CSC/portal.", True),
                ("Land Ownership Record (Patta / Khata / Pattadar Passbook)", True, "Proves cultivable agricultural landholding in the farmer family's name.", "Official Record of Rights (RoR) issued by state revenue department.", "Verify survey numbers and owner name match Aadhaar.", True),
                ("Bank Account Details (DBT Enabled)", True, "Installments are transferred directly via Aadhaar Payment Bridge.", "Active savings bank passbook.", "Confirm Aadhaar seeding at your bank branch.", False),
            ],
        },
        {
            "code": "SCH-FRM-002",
            "title": "Pradhan Mantri Fasal Bima Yojana (PMFBY Crop Insurance)",
            "slug": "pradhan-mantri-fasal-bima-yojana",
            "category": "farmer-welfare",
            "state": "All India (Participating States)",
            "audience": "Loanee & Non-Loanee Farmers, Tenant Farmers",
            "description": "Demonstration reference for comprehensive crop insurance protecting farmers against yield loss caused by unpreventable natural risks such as drought, flood, hailstorm, or pests.",
            "benefits": "Subsidized crop insurance cover from pre-sowing to post-harvest stages with capped farmer premium share.",
            "procedure": "1. Visit pmfby.gov.in, your bank branch, or nearest CSC.\n2. Select season (Kharif/Rabi) and notified crop.\n3. Upload land/tenancy record and sowing certificate.\n4. Pay nominal farmer premium share and save policy receipt.",
            "prep": "Check whether your crop and village/mandal are notified for the current Kharif or Rabi season before cutoff.",
            "important": "Demonstration/Sample reference data. Cut-off dates vary strictly by state and season—verify on pmfby.gov.in.",
            "url": "https://pmfby.gov.in/",
            "deadline": "Seasonal Kharif/Rabi cutoff dates (verify on state notification)",
            "deadline_verified": False,
            "source": "fasalbima_portal",
            "verified_date": "2026-11-18",
            "status": "approved",
            "popularity": 85,
            "keywords": "crop insurance farmer flood drought agriculture fasal bima kharif rabi",
            "criteria": [
                ("occupation", "Occupation", "eq", "farmer", "Are you a farmer cultivating notified crops?", ["farmer", "student", "salaried", "business", "unemployed"], True, "Open to owner-farmers, sharecroppers, and tenant farmers."),
                ("state", "State", "any", "all", "Which state is your farmland located in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "Crop notifications and insurance agencies are state-specific."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Mandatory KYC identifier for policy enrollment.", "UIDAI identity card.", "Must match bank account name.", False),
                ("Land Record or Tenancy Agreement", True, "Establishes insurable interest in the cultivated land.", "RoR / Land passbook or valid tenant lease agreement.", "Tenant farmers need valid lease/consent document.", True),
                ("Sowing Declaration / Certificate", True, "Confirms the specific notified crop sown for the season.", "Signed sowing certificate from village officer/self-declaration.", "Submit before seasonal enrollment cutoff.", False),
                ("Bank Account Passbook", True, "Required for claim payout settlement.", "Savings/KCC bank account details.", "Keep IFSC and account number accurate.", False),
            ],
        },
        {
            "code": "SCH-SEN-001",
            "title": "Indira Gandhi National Old Age Pension Scheme (IGNOAPS)",
            "slug": "indira-gandhi-national-old-age-pension",
            "category": "senior-citizen-pensions",
            "state": "All India",
            "audience": "Senior Citizens (Age 60+) in Eligible BPL Households",
            "description": "Demonstration reference for monthly social security pension under the National Social Assistance Programme (NSAP) for elderly citizens aged 60 years and above from BPL households.",
            "benefits": "Monthly pension credited directly to beneficiary bank or post office account (central share often topped up by state pension schemes).",
            "procedure": "1. Collect application form from Gram Panchayat / Municipal Ward Office or state e-District portal.\n2. Attach age proof, BPL/Ration card, and bank passbook.\n3. Submit for verification by local social welfare officer.\n4. Track sanction order and monthly disbursement.",
            "prep": "Keep valid age proof showing age 60+ and BPL/Antyodaya card or state eligibility record ready.",
            "important": "Demonstration/Sample reference data. Many states merge central IGNOAPS with state old-age pensions (e.g., Aasara, YSR Pension, Kalaignar, Sandhya Suraksha). Verify locally.",
            "url": "https://nsap.nic.in/",
            "deadline": "Open year-round for eligible senior citizens",
            "deadline_verified": True,
            "source": "nsap_portal",
            "verified_date": "2026-11-22",
            "status": "approved",
            "popularity": 91,
            "keywords": "senior citizen old age pension elderly 60+ retired vridha bpl nsap",
            "criteria": [
                ("age_group", "Age Group", "in", "60_plus", "Are you 60 years of age or older?", ["under_18", "18-25", "26-40", "41-59", "60_plus"], True, "Applicant must be 60 years or older."),
                ("income_category", "Household Economic Category", "in", "below_1l,bpl", "Does your household belong to BPL / below Rs. 1 Lakh annual income category?", ["bpl", "below_1l", "below_2.5l", "above_2.5l"], True, "Published central criterion requires BPL household status (state top-ups may vary)."),
                ("state", "State of Residence", "any", "all", "Which state do you reside in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "State social welfare department processes verification and top-up amounts."),
            ],
            "documents": [
                ("Age Proof Document", True, "Verifies that the citizen has reached 60 years of age.", "Aadhaar Card, Birth Certificate, Voter ID, or Medical Age Certificate.", "Ensure date of birth is clearly recorded.", False),
                ("BPL / Ration Card", True, "Verifies household eligibility under BPL/priority social assistance list.", "State-issued BPL, Antyodaya, or White Ration Card.", "Carry both original and photocopy for verification.", True),
                ("Aadhaar Card", True, "Prevents duplicate pension claims and enables DBT.", "UIDAI identity card.", "Link mobile number or complete biometric verification at Panchayat.", False),
                ("Bank / Post Office Passbook", True, "Required for monthly pension transfer.", "Single or joint account passbook with IFSC.", "Keep account active with periodic KYC.", False),
            ],
        },
        {
            "code": "SCH-EMP-001",
            "title": "National Career Service (NCS) & Skill Training Assistance",
            "slug": "national-career-service-skill-assistance",
            "category": "employment-schemes",
            "state": "All India",
            "audience": "Job Seekers, Youth, Graduates, Skilled & Unskilled Workers",
            "description": "Demonstration reference for free employment matching, career counselling, vocational skill training linkages, and apprenticeship discovery through the National Career Service portal.",
            "benefits": "Free job portal registration, verified employer listings, career counselling sessions, and referrals to government skill training centers.",
            "procedure": "1. Visit www.ncs.gov.in and click 'Register as Job Seeker'.\n2. Verify identity via Aadhaar, PAN, or e-Shram UAN.\n3. Enter educational qualifications, skills, and preferred job locations.\n4. Browse verified vacancies, job fairs, and skill programs.",
            "prep": "Prepare an updated resume, educational certificates, and skill/ITI certificates if applicable.",
            "important": "Demonstration/Sample reference data. NCS services are completely free for job seekers—never pay agents for government job portal registration.",
            "url": "https://www.ncs.gov.in/",
            "deadline": "Open year-round (individual job fairs and skill batches have batch dates)",
            "deadline_verified": True,
            "source": "ncs_portal",
            "verified_date": "2026-11-28",
            "status": "approved",
            "popularity": 87,
            "keywords": "job seeker employment career skill training apprenticeship udyogam rojgar youth graduate",
            "criteria": [
                ("age_group", "Age Group", "in", "18-25,26-40,41-59", "What is your age group?", ["under_18", "18-25", "26-40", "41-59", "60_plus"], True, "Working-age job seekers (18+) can register for employment and skill services."),
                ("occupation", "Current Status / Occupation", "in", "unemployed,student,other,farmer", "What is your current employment or activity status?", ["unemployed", "student", "salaried", "farmer", "business", "other"], True, "Designed for job seekers, fresh graduates, and workers seeking better opportunities."),
                ("education_level", "Highest Education Level", "any", "all", "What is your highest completed or ongoing education level?", ["school", "intermediate", "diploma", "undergraduate", "btech", "postgraduate"], False, "Helps match appropriate jobs, apprenticeships, and skill courses."),
            ],
            "documents": [
                ("Aadhaar Card / Valid Photo ID", True, "Establishes verified job seeker profile on NCS.", "Aadhaar, PAN, or Voter ID.", "Keep mobile active for OTP verification.", False),
                ("Educational & Skill Certificates", True, "Helps employers and counsellors validate qualifications.", "10th/12th/Degree/ITI/Diploma marksheets.", "Scan clearly into PDF format.", False),
                ("Updated Resume / CV", False, "Speeds up applications to verified employers and job fairs.", "1-2 page summary of skills and experience.", "NCS also offers a built-in resume builder.", False),
            ],
        },
        {
            "code": "SCH-HLT-001",
            "title": "Ayushman Bharat – Pradhan Mantri Jan Arogya Yojana (PM-JAY)",
            "slug": "ayushman-bharat-pm-jay",
            "category": "health-and-public-welfare",
            "state": "All India (Participating States)",
            "audience": "Economically Vulnerable Families & Senior Citizens (70+ Expansion)",
            "description": "Demonstration reference for public health assurance providing cashless secondary and tertiary hospitalization coverage at empanelled public and private hospitals.",
            "benefits": "Cashless treatment coverage up to published annual family limit per year at empanelled hospitals (verify state co-branded scheme rules on pmjay.gov.in).",
            "procedure": "1. Check eligibility on beneficiary.nha.gov.in or via Ayushman App using mobile/Ration Card/Aadhaar.\n2. Complete e-KYC verification and download your Ayushman Card.\n3. Present the card at any empanelled hospital's Ayushman Mitra desk for cashless admission.",
            "prep": "Check whether your family appears in the SECC/NFSA/State Health database or senior citizen 70+ category.",
            "important": "Demonstration/Sample reference data. Hospital empanelment and state scheme integration (e.g., Aarogyasri, CMCHIS) vary by state—verify directly on pmjay.gov.in.",
            "url": "https://pmjay.gov.in/",
            "deadline": "Ongoing beneficiary enrollment",
            "deadline_verified": True,
            "source": "pmjay_portal",
            "verified_date": "2026-12-03",
            "status": "approved",
            "popularity": 94,
            "keywords": "health hospital insurance medical cashless ayushman bharat pmjay aarogyasri family",
            "criteria": [
                ("income_category", "Household Category", "in", "bpl,below_1l,below_2.5l", "Does your family fall under BPL / SECC / Priority Ration Card category (or age 70+ senior)?", ["bpl", "below_1l", "below_2.5l", "above_2.5l"], True, "Eligibility is determined via SECC/state priority lists (with expanded coverage for seniors 70+)."),
                ("state", "State", "any", "all", "Which state do you reside in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "Many states integrate PM-JAY with state health assurance trusts."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Required for e-KYC and issuing the digital Ayushman Card.", "UIDAI Aadhaar card of family member.", "Verify Aadhaar details match Ration Card.", False),
                ("Ration Card / Family ID", True, "Links family members under the verified household entitlement.", "NFSA / State Priority Ration Card.", "Bring original card to Ayushman Mitra or CSC.", True),
            ],
        },
        {
            "code": "SCH-HSG-001",
            "title": "Pradhan Mantri Awas Yojana (PMAY – Urban & Gramin)",
            "slug": "pradhan-mantri-awas-yojana",
            "category": "housing-schemes",
            "state": "All India",
            "audience": "Families Without a Pucca House (EWS / LIG / Rural Households)",
            "description": "Demonstration reference for affordable housing support helping eligible homeless or kutcha-house families construct or acquire a pucca dwelling unit with basic amenities.",
            "benefits": "Financial assistance / interest subsidy for construction or enhancement of a pucca house (exact assistance depends on Urban vs. Gramin component).",
            "procedure": "1. Check Gramin (pmayg.nic.in) via Gram Panchayat or Urban (pmaymis.gov.in) via Municipal Body.\n2. Verify household inclusion in housing survey/assessment list.\n3. Submit Aadhaar, bank details, and land/site proof.\n4. Geo-tagged stage verification releases installments.",
            "prep": "Confirm that no adult family member already owns a pucca house anywhere in India.",
            "important": "Demonstration/Sample reference data. Beware of unofficial websites charging fees for PMAY forms.",
            "url": "https://pmaymis.gov.in/",
            "deadline": "Verify active municipal/panchayat survey windows",
            "deadline_verified": False,
            "source": "pmay_portal",
            "verified_date": "2026-11-12",
            "status": "approved",
            "popularity": 88,
            "keywords": "housing house home pucca awas pmay urban gramin shelter illu",
            "criteria": [
                ("income_category", "Household Income Group", "in", "bpl,below_1l,below_2.5l,2.5l_to_5l", "What is your annual household income category?", ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l", "above_5l"], True, "EWS (up to Rs. 3L) and LIG (up to Rs. 6L) thresholds apply for urban components; rural uses deprivation lists."),
                ("state", "State", "any", "all", "Which state is the proposed house located in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "Implemented through state urban local bodies and rural panchayats."),
            ],
            "documents": [
                ("Aadhaar Card (All Adult Family Members)", True, "Prevents duplicate housing claims across India.", "UIDAI Aadhaar cards.", "Ensure Aadhaar consent form is signed.", False),
                ("Income Certificate", True, "Establishes EWS/LIG category eligibility.", "Revenue authority certificate.", "Verify validity period.", True),
                ("Land / Plot Ownership or Allotment Proof", True, "Required for Beneficiary-Led Construction (BLC).", "Patta, sale deed, or house-site allotment.", "Not needed if applying under rental/allotted flat verticals.", True),
                ("Bank Account Passbook", True, "Stage-wise DBT subsidy transfer.", "Active savings account in beneficiary's name.", "Must be Aadhaar-linked.", False),
            ],
        },
        {
            "code": "SCH-WMN-001",
            "title": "Mission Shakti & Women Self-Help Livelihood Support",
            "slug": "mission-shakti-women-livelihood",
            "category": "women-welfare",
            "state": "All India",
            "audience": "Women, Self-Help Group (SHG) Members & Women Entrepreneurs",
            "description": "Demonstration reference for women empowerment, skill development, One Stop Centre assistance, and SHG livelihood & micro-enterprise credit linkage.",
            "benefits": "Access to SHG revolving funds, low-interest livelihood credit linkage, skill training, and safety/support services.",
            "procedure": "1. Connect with local Anganwadi / Block Mission Management Unit / State Rural/Urban Livelihood Mission.\n2. Join or verify an active Women Self-Help Group (SHG).\n3. Apply for skill training or micro-enterprise credit support.",
            "prep": "Keep Aadhaar, active bank account, and SHG membership details (if enrolled) ready.",
            "important": "Demonstration/Sample reference data. Specific sub-schemes (Sambal, Samarthya, Lakhpati Didi) operate via state livelihood missions—verify locally.",
            "url": "https://wcd.nic.in/",
            "deadline": "Ongoing enrollment through local SHG & WCD units",
            "deadline_verified": True,
            "source": "wcd_shakti",
            "verified_date": "2026-11-25",
            "status": "approved",
            "popularity": 83,
            "keywords": "women welfare shg self help group entrepreneur livelihood mahila mission shakti",
            "criteria": [
                ("age_group", "Age Group", "in", "18-25,26-40,41-59,60_plus", "Are you 18 years or older?", ["under_18", "18-25", "26-40", "41-59", "60_plus"], True, "Adult women (18+) are eligible for SHG and livelihood programs."),
                ("state", "State", "any", "all", "Which state do you reside in?", ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], True, "State Rural/Urban Livelihood Missions coordinate local groups."),
            ],
            "documents": [
                ("Aadhaar Card", True, "Identity and bank linkage verification.", "UIDAI Aadhaar card.", "Keep mobile linked for OTP.", False),
                ("Bank Account Passbook", True, "Direct transfer of revolving funds or enterprise loans.", "Individual or SHG linked savings account.", "Ensure active KYC.", False),
                ("SHG Membership / Residence Proof", False, "Confirms membership in local women's self-help group.", "SHG passbook or local residence proof.", "Obtain from your Village/Ward Organization.", False),
            ],
        },
        {
            "code": "SCH-DRAFT-999",
            "title": "Unverified Draft Grant Scheme 2027 (Pending Admin Review)",
            "slug": "unverified-draft-grant-2027",
            "category": "employment-schemes",
            "state": "All India",
            "audience": "Pending Review",
            "description": "Internal unapproved draft entry used solely to verify that unapproved schemes are excluded from citizen search and AI assistant responses.",
            "benefits": "Pending verification.",
            "procedure": "Not approved for public guidance.",
            "prep": "Not approved.",
            "important": "Pending admin verification.",
            "url": "https://example.gov.in/draft",
            "deadline": "Unverified",
            "deadline_verified": False,
            "source": "pending_draft_src",
            "verified_date": "2026-12-10",
            "status": "pending",
            "popularity": 1,
            "keywords": "draft unapproved secret internal testgrant2027",
            "criteria": [],
            "documents": [],
        },
    ]

    first_approved_scheme = None
    for item in schemes_spec:
        scheme = GovernmentScheme(
            scheme_code=item["code"],
            title=item["title"],
            slug=item["slug"],
            category_id=cat_map[item["category"]].id,
            state=item["state"],
            target_audience=item["audience"],
            description=item["description"],
            benefits=item["benefits"],
            application_procedure=item["procedure"],
            preparation_instructions=item["prep"],
            important_instructions=item["important"],
            official_url=item["url"],
            deadline_info=item["deadline"],
            deadline_verified=item["deadline_verified"],
            source_id=src_map[item["source"]].id,
            last_verified_date=item["verified_date"],
            verification_status=item["status"],
            is_sample_demo=True,
            popularity_score=item["popularity"],
            keywords=item["keywords"],
        )
        db.add(scheme)
        db.flush()
        if item["status"] == "approved" and first_approved_scheme is None:
            first_approved_scheme = scheme

        for fname, label, op, exp, prompt, opts, req, expl in item["criteria"]:
            db.add(EligibilityCriterion(
                scheme_id=scheme.id,
                field_name=fname,
                label=label,
                operator=op,
                expected_value=exp,
                question_prompt=prompt,
                options_json=json.dumps(opts),
                is_required=req,
                explanation=expl,
            ))

        for dname, mand, why, what, tip, needs_ver in item["documents"]:
            db.add(RequiredDocument(
                scheme_id=scheme.id,
                document_name=dname,
                is_mandatory=mand,
                why_required=why,
                what_it_is=what,
                preparation_tip=tip,
                needs_verification=needs_ver,
            ))

    # 6. Seed Smart Verified Notifications for Demo Citizen
    if first_approved_scheme:
        db.add(Notification(
            user_id=citizen_user.id,
            scheme_id=first_approved_scheme.id,
            notif_type="scheme_update",
            title="Approved Reference Updated: Post-Matric Scholarship",
            message="Demonstration alert: Please verify your Aadhaar-bank NPCI seeding and Income Certificate validity before applying on the official portal.",
            is_read=False,
            is_verified=True,
        ))

    db.commit()
