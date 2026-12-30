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


def test_all_13_public_pages_render_and_no_exposed_passwords(client: TestClient):
    routes = [
        "/",
        "/assistant",
        "/schemes",
        "/schemes/1",
        "/eligibility",
        "/checklist",
        "/application-guidance",
        "/apply/1",
        "/dashboard",
        "/saved",
        "/about",
        "/contact",
        "/auth",
    ]
    for path in routes:
        resp = client.get(path)
        assert resp.status_code == 200, f"Page {path} failed with {resp.status_code}"
        assert "JanMitra AI" in resp.text or "AI for Citizen" in resp.text
        assert "Admin@12345" not in resp.text
        assert "TestAdminStrong!2026" not in resp.text


def test_scenario_1_scholarship_english(client: TestClient):
    resp = client.post("/api/assistant/chat", json={
        "message": "I am a B.Tech student looking for a scholarship",
        "language": "en",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["language"] == "en"
    assert "Scholarship" in data["active_scheme"]["title"]
    assert len(data["sources"]) >= 1
    assert data["collected_profile"].get("student_status") == "enrolled"
    assert "state" in data["reply"].lower()


def test_scenario_2_and_3_telugu_then_switch_to_english_with_full_case_file(client: TestClient):
    # Complete Student Scholarship Journey: Telugu code-mixed -> State -> English switch + Income -> Auto ServiceCase + PDF
    r1 = client.post("/api/assistant/chat", json={
        "message": "Naku scholarship kavali. Nenu B.Tech second year chaduvutunna.",
        "language": "te",
    })
    assert r1.status_code == 200
    d1 = r1.json()
    conv_id = d1["conversation_id"]
    assert d1["language"] == "te"
    assert "Scholarship" in d1["active_scheme"]["title"]
    assert d1["collected_profile"].get("education_level") == "btech"

    r2 = client.post("/api/assistant/chat", json={
        "conversation_id": conv_id,
        "message": "Telangana",
        "language": "te",
    })
    assert r2.status_code == 200
    assert r2.json()["collected_profile"].get("state") == "Telangana"

    r3 = client.post("/api/assistant/chat", json={
        "conversation_id": conv_id,
        "message": "Switch to English, my family income is below 2.5 lakh",
        "language": "en",
    })
    assert r3.status_code == 200
    d3 = r3.json()
    assert d3["language"] == "en"
    assert d3["collected_profile"].get("state") == "Telangana"
    assert d3["collected_profile"].get("education_level") == "btech"
    assert d3["eligibility_preview"]["status"] == "potential_match"
    assert d3["case_id"] is not None
    assert d3["case_file_pdf_url"] == f"/api/cases/{d3['case_id']}/pdf"
    assert "not an official" in d3["reply"].lower()

    pdf_resp = client.get(d3["case_file_pdf_url"])
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF")


def test_scenario_4_background_noise_and_transcript_correction(client: TestClient):
    r1 = client.post("/api/assistant/chat", json={
        "message": "[noise] ???",
        "language": "en",
        "transcript_confidence": 0.35,
    })
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["intent"] == "noise_clarification"
    assert d1["needs_transcript_review"] is True

    r2 = client.post("/api/assistant/correct-transcript", json={
        "message_id": d1["user_message_id"],
        "corrected_text": "I am a farmer looking for PM-KISAN support",
    })
    assert r2.status_code == 200
    assert "KISAN" in r2.json()["active_scheme"]["title"]


def test_scenario_5_and_6_incomplete_info_missing_document_ocr_and_tickets(client: TestClient):
    r_eval_inc = client.post("/api/eligibility/evaluate", json={
        "scheme_id": 1,
        "profile": {"student_status": "enrolled", "education_level": "btech"},
    })
    assert r_eval_inc.status_code == 200
    ev_inc = r_eval_inc.json()["evaluation"]
    assert ev_inc["status"] == "more_information_required"
    assert len(ev_inc["missing_fields"]) >= 1

    r_eval_ok = client.post("/api/eligibility/evaluate", json={
        "scheme_id": 1,
        "profile": {
            "student_status": "enrolled",
            "education_level": "btech",
            "state": "Telangana",
            "income_category": "below_2.5l",
        },
    })
    assert r_eval_ok.status_code == 200
    payload = r_eval_ok.json()
    assert payload["evaluation"]["status"] == "potential_match"
    case_id = payload["case_id"]
    checklist = payload["checklist"]
    assert len(checklist) >= 3

    first_item_id = checklist[0]["id"]
    r_upd = client.patch(f"/api/checklists/items/{first_item_id}", json={"status": "available"})
    assert r_upd.status_code == 200
    assert r_upd.json()["status"] == "available"

    for pdf_url in [f"/api/cases/{case_id}/pdf", "/api/schemes/1/checklist-pdf", "/api/schemes/1/guidance-pdf"]:
        pdf_resp = client.get(pdf_url)
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content.startswith(b"%PDF")

    # Document OCR Assistant: text file analysis works; image OCR without LLM_API_KEY honestly reports unavailable
    ocr_txt = client.post("/api/documents/ocr", files={"file": ("income.txt", b"Tehsildar Income Certificate valid 2026", "text/plain")})
    assert ocr_txt.status_code == 200
    assert ocr_txt.json()["available"] is True
    assert ocr_txt.json()["analysis"]["detected_document_type"] == "Income Certificate"

    ocr_img = client.post("/api/documents/ocr", files={"file": ("scan.png", b"\x89PNG\r\n\x1a\n", "image/png")})
    assert ocr_img.status_code == 200
    assert ocr_img.json()["available"] is False

    # Human assistance ticket creation & tracking
    t_resp = client.post("/api/feedback", json={
        "feedback_type": "human_assistance",
        "contact_info": "citizen.help@example.com",
        "comment": "Need guidance on Telangana ePass bonafide upload",
    })
    assert t_resp.status_code == 200
    t_code = t_resp.json()["ticket_code"]
    assert t_code.startswith("TKT-")
    tickets = client.get("/api/tickets").json()["tickets"]
    assert any(t["ticket_code"] == t_code for t in tickets)


def test_scenario_7_ambiguous_eligibility_question(client: TestClient):
    resp = client.post("/api/assistant/chat", json={
        "message": "Am I eligible?",
        "language": "en",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["intent"] == "ambiguous_eligibility"
    assert "not" in data["reply"].lower() and "official" in data["reply"].lower()


def test_scenario_8_unsupported_and_unapproved_scheme_blocked(client: TestClient):
    r1 = client.post("/api/assistant/chat", json={
        "message": "Tell me about Mars Colonization Free Rocket Subsidy",
        "language": "en",
    })
    assert r1.status_code == 200
    assert r1.json()["intent"] == "unsupported_scheme"
    assert r1.json()["needs_human_assistance"] is True

    r2 = client.post("/api/assistant/chat", json={
        "message": "Tell me about testgrant2027",
        "language": "en",
    })
    assert r2.status_code == 200
    assert r2.json()["intent"] == "unsupported_scheme"
    assert client.get("/api/schemes?q=testgrant2027").json()["count"] == 0


def test_scenario_9_unrelated_question(client: TestClient):
    resp = client.post("/api/assistant/chat", json={
        "message": "Who won the IPL cricket match yesterday?",
        "language": "en",
    })
    assert resp.status_code == 200
    assert resp.json()["intent"] == "out_of_scope"
    assert "government" in resp.json()["reply"].lower()


def test_scenario_10_admin_rbac_ai_eval_and_source_gate(client: TestClient):
    assert client.get("/api/admin/overview").status_code == 401
    assert client.get("/admin").status_code == 403

    # Register a regular citizen and confirm admin routes remain forbidden (403)
    reg = client.post("/api/auth/register", json={
        "full_name": "Regular Citizen",
        "email": "regular.citizen@example.com",
        "password": "CitizenUser!2026",
        "consent_given": True,
    })
    assert reg.status_code == 201
    assert client.get("/api/admin/overview").status_code == 403
    assert client.get("/admin").status_code == 403

    # Log in as env-configured admin
    r_adm = client.post("/api/auth/login", json={
        "email": "admin@janmitra.test",
        "password": "TestAdminStrong!2026",
    })
    assert r_adm.status_code == 200
    assert client.get("/api/admin/overview").status_code == 200
    assert client.get("/admin").status_code == 200

    # AI Evaluation Dashboard metrics
    ev = client.get("/api/admin/ai-evaluation")
    assert ev.status_code == 200
    assert ev.json()["evaluation"]["total_assistant_turns"] >= 1

    # Source approval gate & Criteria CRUD
    src_resp = client.post("/api/admin/sources/upload", data={
        "title": "New Skill Voucher Circular",
        "publisher": "Skill Dept",
        "source_url": "https://skillindia.gov.in/",
        "extracted_text": "Special rural digital skill voucher program uniquetoken991",
    })
    assert src_resp.status_code == 200
    src_id = src_resp.json()["id"]

    sch_resp = client.post("/api/admin/schemes", json={
        "scheme_code": "SCH-SKILL-991",
        "title": "Rural Digital Skill Voucher",
        "category_id": 5,
        "state": "All India",
        "target_audience": "Youth",
        "description": "Skill voucher reference uniquetoken991",
        "benefits": "Free digital literacy training",
        "application_procedure": "Register on NCS portal",
        "official_url": "https://www.ncs.gov.in/",
        "source_id": src_id,
        "keywords": "uniquetoken991 skill voucher",
    })
    assert sch_resp.status_code == 201
    sch_id = sch_resp.json()["id"]

    assert client.post(f"/api/admin/schemes/{sch_id}/verify", json={"status": "approved"}).status_code == 400
    assert client.get("/api/schemes?q=uniquetoken991").json()["count"] == 0

    assert client.post(f"/api/admin/sources/{src_id}/approve", json={"status": "approved"}).status_code == 200
    assert client.post(f"/api/admin/schemes/{sch_id}/verify", json={"status": "approved"}).status_code == 200
    assert client.get("/api/schemes?q=uniquetoken991").json()["count"] == 1

    # Audit logs recorded unauthorized access attempts
    logs = client.get("/api/admin/logs").json()["audit_logs"]
    actions = {l["action"] for l in logs}
    assert "unauthorized_admin_access" in actions or "forbidden_admin_access" in actions

    # Privacy controls: consent requirement & account deletion
    client.post("/api/auth/logout")
    assert client.post("/api/auth/register", json={
        "full_name": "No Consent",
        "email": "noconsent@example.com",
        "password": "Password123",
        "consent_given": False,
    }).status_code == 400

    assert client.post("/api/auth/login", json={
        "email": "regular.citizen@example.com",
        "password": "CitizenUser!2026",
    }).status_code == 200
    assert client.delete("/api/auth/account").status_code == 200
    assert client.get("/api/auth/me").json()["authenticated"] is False
