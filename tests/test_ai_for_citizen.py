import os
import pytest
from fastapi.testclient import TestClient

# Isolated test database & env-configured test admin credentials
os.environ["DATABASE_URL"] = "sqlite:///./data/test_ai_for_citizen.db"
os.environ["ADMIN_BOOTSTRAP_EMAIL"] = "admin@janmitra.test"
os.environ["ADMIN_BOOTSTRAP_PASSWORD"] = "TestAdminStrong!2026"

from app.main import app  # noqa: E402
from app.database import Base, engine  # noqa: E402


@pytest.fixture(scope="module")
def client():
    db_path = os.path.join("data", "test_ai_for_citizen.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


def test_01_all_pages_and_no_exposed_passwords(client: TestClient):
    routes = [
        "/", "/assistant", "/schemes", "/schemes/1", "/eligibility",
        "/checklist", "/application-guidance", "/apply/1",
        "/dashboard", "/saved", "/about", "/contact", "/auth",
    ]
    for path in routes:
        resp = client.get(path)
        assert resp.status_code == 200, f"Page {path} failed with {resp.status_code}"
        assert "JanMitra AI" in resp.text
        assert "Admin@12345" not in resp.text
        assert "TestAdminStrong!2026" not in resp.text


def test_02_english_and_telugu_conversation_and_language_switch(client: TestClient):
    # Scenario 2: English conversation via /api/chat
    r_en = client.post("/api/chat", json={
        "message": "I am a B.Tech student looking for a scholarship",
        "language": "en",
    })
    assert r_en.status_code == 200
    d_en = r_en.json()
    assert d_en["language"] == "en"
    assert "Scholarship" in d_en["active_scheme"]["title"]
    assert len(d_en["sources"]) >= 1

    # Scenario 1 & 3 & 4: Telugu + Telugu-English mixed speech -> State -> Language switch -> Case File + PDF
    r1 = client.post("/api/chat", json={
        "message": "Naku scholarship kavali. Nenu B.Tech second year chaduvutunna.",
        "language": "te",
    })
    assert r1.status_code == 200
    d1 = r1.json()
    conv_id = d1["conversation_id"]
    assert d1["language"] == "te"
    assert d1["collected_profile"].get("education_level") == "btech"

    r2 = client.post("/api/chat", json={
        "conversation_id": conv_id,
        "message": "Telangana",
        "language": "te",
    })
    assert r2.status_code == 200
    assert r2.json()["collected_profile"].get("state") == "Telangana"

    r3 = client.post("/api/chat", json={
        "conversation_id": conv_id,
        "message": "Switch to English, my family income is below 2.5 lakh",
        "language": "en",
    })
    assert r3.status_code == 200
    d3 = r3.json()
    assert d3["language"] == "en"
    assert d3["collected_profile"].get("state") == "Telangana"
    assert d3["eligibility_preview"]["status"] == "potential_match"
    assert d3["case_reference"].startswith("JM-CASE-")
    assert "not an official" in d3["reply"].lower()

    pdf_resp = client.post("/api/reports/pdf", json={"case_id": d3["case_id"]})
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


def test_03_voice_endpoints_and_background_noise(client: TestClient):
    # Scenario 5: Background noise handling & transcript correction
    r1 = client.post("/api/chat", json={
        "message": "[noise] ???",
        "language": "en",
        "transcript_confidence": 0.35,
    })
    assert r1.status_code == 200
    assert r1.json()["intent"] == "noise_clarification"
    assert r1.json()["needs_transcript_review"] is True

    r2 = client.post("/api/assistant/correct-transcript", json={
        "message_id": r1.json()["user_message_id"],
        "corrected_text": "I am a farmer looking for PM-KISAN support",
    })
    assert r2.status_code == 200
    assert "KISAN" in r2.json()["active_scheme"]["title"]

    # Scenario 15: Unconfigured server STT honestly reports available=False
    vt = client.post("/api/voice/transcribe", data={"language": "te"}, files={"audio": ("clip.wav", b"RIFFDATA", "audio/wav")})
    assert vt.status_code == 200
    assert vt.json()["available"] is False
    assert vt.json()["locale"] == "te-IN"

    vs = client.post("/api/voice/speak", json={"text": "**Scholarship** ready", "language": "te"})
    assert vs.status_code == 200
    assert vs.json()["locale"] == "te-IN"
    assert vs.json()["clean_text"] == "Scholarship ready"


def test_04_scheme_search_and_filters(client: TestClient):
    # Scenario 10 & 11: Scheme search + category/state/audience filters
    r_search = client.get("/api/schemes/search?q=student+financial+assistance")
    assert r_search.status_code == 200
    assert r_search.json()["count"] >= 1

    r_cat = client.get("/api/schemes/search?category=farmer-welfare&audience=Farmers")
    assert r_cat.status_code == 200
    assert any("KISAN" in s["title"] for s in r_cat.json()["schemes"])


def test_05_eligibility_missing_docs_cases_ocr_and_pdfs(client: TestClient):
    # Scenario 6 & 7 & 12: Incomplete info, missing docs, /api/cases, /api/reports/pdf
    r_inc = client.post("/api/eligibility/check", json={
        "scheme_id": 1,
        "profile": {"student_status": "enrolled", "education_level": "btech"},
    })
    assert r_inc.status_code == 200
    assert r_inc.json()["evaluation"]["status"] == "more_information_required"

    r_ok = client.post("/api/cases", json={
        "scheme_id": 1,
        "profile": {"student_status": "enrolled", "education_level": "btech", "state": "Telangana", "income_category": "below_2.5l"},
    })
    assert r_ok.status_code == 200
    d_ok = r_ok.json()
    assert d_ok["case_reference"].startswith("JM-CASE-")
    case_id = d_ok["case_id"]

    cases_list = client.get("/api/cases").json()["cases"]
    assert any(c["id"] == case_id for c in cases_list)

    chk = client.post("/api/checklist/generate", json={"scheme_id": 1}).json()["items"]
    assert len(chk) >= 3
    assert client.patch(f"/api/checklists/items/{chk[0]['id']}", json={"status": "available"}).json()["status"] == "available"

    for payload in [
        {"case_id": case_id},
        {"scheme_id": 1, "report_type": "checklist"},
        {"scheme_id": 1, "report_type": "guidance"},
    ]:
        pdf_r = client.post("/api/reports/pdf", json=payload)
        assert pdf_r.status_code == 200
        assert pdf_r.content.startswith(b"%PDF")

    ocr_txt = client.post("/api/documents/ocr", files={"file": ("income.txt", b"Tehsildar Income Certificate 2026", "text/plain")})
    assert ocr_txt.status_code == 200
    assert ocr_txt.json()["available"] is True

    ocr_img = client.post("/api/documents/ocr", files={"file": ("scan.png", b"\x89PNG", "image/png")})
    assert ocr_img.status_code == 200
    assert ocr_img.json()["available"] is False


def test_06_ambiguous_unsupported_and_unrelated_queries(client: TestClient):
    # Scenario 8: Ambiguous eligibility
    r_amb = client.post("/api/chat", json={"message": "Am I eligible?", "language": "en"})
    assert r_amb.status_code == 200
    assert r_amb.json()["intent"] == "ambiguous_eligibility"

    # Scenario 9: Unsupported & unapproved draft scheme isolation
    r_uns = client.post("/api/chat", json={"message": "Tell me about Mars Colonization Free Rocket Subsidy", "language": "en"})
    assert r_uns.status_code == 200
    assert r_uns.json()["intent"] == "unsupported_scheme"

    r_draft = client.post("/api/chat", json={"message": "Tell me about testgrant2027", "language": "en"})
    assert r_draft.status_code == 200
    assert r_draft.json()["intent"] == "unsupported_scheme"
    assert client.get("/api/schemes/search?q=testgrant2027").json()["count"] == 0

    # Unrelated query
    r_unr = client.post("/api/chat", json={"message": "Who won the IPL cricket match?", "language": "en"})
    assert r_unr.status_code == 200
    assert r_unr.json()["intent"] == "out_of_scope"


def test_07_dashboard_persistence_tickets_and_admin_rbac(client: TestClient):
    # Scenario 13 & 14: Support tickets, Admin RBAC, Category CRUD, Dashboard persistence, Deletion
    t_res = client.post("/api/support/tickets", json={
        "scheme_id": 1,
        "contact_info": "citizen@example.org",
        "subject": "Scholarship Help",
        "description": "Need bonafide guidance",
    })
    assert t_res.status_code == 200
    t_code = t_res.json()["ticket_code"]
    assert t_code.startswith("TKT-")
    assert any(t["ticket_code"] == t_code for t in client.get("/api/support/tickets").json()["tickets"])

    # Unauthorized admin access blocked
    assert client.get("/api/admin/overview").status_code == 401
    assert client.get("/admin").status_code == 403

    # Citizen registration + dashboard persistence
    reg = client.post("/api/auth/register", json={
        "full_name": "Persistent Citizen",
        "email": "persist@example.com",
        "password": "CitizenStrong!2026",
        "consent_given": True,
    })
    assert reg.status_code == 201
    assert client.get("/api/admin/overview").status_code == 403
    assert client.post("/api/schemes/1/save").json()["saved"] is True
    assert len(client.get("/api/dashboard").json()["saved_schemes"]) == 1

    # Admin login + Category CRUD + Ticket resolution + AI evaluation
    assert client.post("/api/auth/login", json={
        "email": "admin@janmitra.test",
        "password": "TestAdminStrong!2026",
    }).status_code == 200
    assert client.get("/api/admin/overview").status_code == 200
    assert client.get("/api/admin/ai-evaluation").status_code == 200

    cat_r = client.post("/api/admin/categories", json={"name": "Disability Support", "description": "Assistive schemes"})
    assert cat_r.status_code == 201
    cat_id = cat_r.json()["id"]
    assert client.delete(f"/api/admin/categories/{cat_id}").status_code == 200

    adm_t = client.get("/api/admin/tickets").json()["tickets"]
    assert any(t["ticket_code"] == t_code for t in adm_t)
    tid = next(t["id"] for t in adm_t if t["ticket_code"] == t_code)
    assert client.patch(f"/api/admin/tickets/{tid}", json={"status": "resolved"}).json()["status"] == "resolved"

    # Citizen deletes account permanently
    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"email": "persist@example.com", "password": "CitizenStrong!2026"})
    assert client.delete("/api/auth/account").status_code == 200
    assert client.get("/api/auth/me").json()["authenticated"] is False
