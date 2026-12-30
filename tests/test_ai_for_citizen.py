import os
import pytest
from fastapi.testclient import TestClient

# Use an isolated test database so local dev data stays clean
os.environ["DATABASE_URL"] = "sqlite:///./data/test_ai_for_citizen.db"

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


def test_all_13_public_pages_render(client: TestClient):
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
        assert "AI for Citizen" in resp.text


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


def test_scenario_2_and_3_telugu_then_switch_to_english_with_context_retention(client: TestClient):
    # Scenario 2: Code-mixed Telugu query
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

    # Provide state in Telugu
    r2 = client.post("/api/assistant/chat", json={
        "conversation_id": conv_id,
        "message": "Telangana",
        "language": "te",
    })
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["collected_profile"].get("state") == "Telangana"

    # Scenario 3: Switch from Telugu to English mid-conversation
    r3 = client.post("/api/assistant/chat", json={
        "conversation_id": conv_id,
        "message": "Switch to English, my family income is below 2.5 lakh",
        "language": "en",
    })
    assert r3.status_code == 200
    d3 = r3.json()
    assert d3["language"] == "en"
    # Context retained: should NOT ask for state again, and should reach potential match summary
    assert d3["collected_profile"].get("state") == "Telangana"
    assert d3["collected_profile"].get("education_level") == "btech"
    assert d3["eligibility_preview"]["status"] == "potential_match"
    assert "not an official" in d3["reply"].lower()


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
    d2 = r2.json()
    assert "KISAN" in d2["active_scheme"]["title"]


def test_scenario_5_and_6_incomplete_info_missing_document_and_pdfs(client: TestClient):
    # Scenario 5: Incomplete info in Eligibility Guidance
    r_eval_inc = client.post("/api/eligibility/evaluate", json={
        "scheme_id": 1,
        "profile": {"student_status": "enrolled", "education_level": "btech"},
    })
    assert r_eval_inc.status_code == 200
    ev_inc = r_eval_inc.json()["evaluation"]
    assert ev_inc["status"] == "more_information_required"
    assert len(ev_inc["missing_fields"]) >= 1

    # Complete info -> Potential match + Case File + Checklist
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

    # Scenario 6: Mark one document available and keep others missing/needs_verification
    first_item_id = checklist[0]["id"]
    r_upd = client.patch(f"/api/checklists/items/{first_item_id}", json={"status": "available"})
    assert r_upd.status_code == 200
    assert r_upd.json()["status"] == "available"

    # Verify PDF generators produce real PDFs
    for pdf_url in [f"/api/cases/{case_id}/pdf", "/api/schemes/1/checklist-pdf", "/api/schemes/1/guidance-pdf"]:
        pdf_resp = client.get(pdf_url)
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content.startswith(b"%PDF")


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
    # Unsupported scheme query
    r1 = client.post("/api/assistant/chat", json={
        "message": "Tell me about Mars Colonization Free Rocket Subsidy",
        "language": "en",
    })
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["intent"] == "unsupported_scheme"
    assert d1["needs_human_assistance"] is True

    # Ensure seeded unapproved draft scheme ('testgrant2027' / SCH-DRAFT-999) NEVER surfaces
    r2 = client.post("/api/assistant/chat", json={
        "message": "Tell me about testgrant2027",
        "language": "en",
    })
    assert r2.status_code == 200
    assert r2.json()["intent"] == "unsupported_scheme"

    r_search = client.get("/api/schemes?q=testgrant2027")
    assert r_search.status_code == 200
    assert r_search.json()["count"] == 0


def test_scenario_9_unrelated_question(client: TestClient):
    resp = client.post("/api/assistant/chat", json={
        "message": "Who won the IPL cricket match yesterday?",
        "language": "en",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["intent"] == "out_of_scope"
    assert "government" in data["reply"].lower()


def test_scenario_10_admin_unauthorized_and_authorized_workflow(client: TestClient):
    # Anonymous access to admin API & page must fail
    assert client.get("/api/admin/overview").status_code == 401
    assert client.get("/admin").status_code == 403

    # Citizen user cannot access admin API or page
    r_login_cit = client.post("/api/auth/login", json={
        "email": "citizen@example.com",
        "password": "Citizen@123",
    })
    assert r_login_cit.status_code == 200
    assert client.get("/api/admin/overview").status_code == 403
    assert client.get("/admin").status_code == 403

    # Authorized admin login succeeds
    r_login_adm = client.post("/api/auth/login", json={
        "email": "admin@aiforcitizen.gov.demo",
        "password": "Admin@12345",
    })
    assert r_login_adm.status_code == 200
    assert client.get("/api/admin/overview").status_code == 200
    assert client.get("/admin").status_code == 200

    # Verify audit logs captured the unauthorized access attempts
    logs = client.get("/api/admin/logs").json()["audit_logs"]
    actions = {l["action"] for l in logs}
    assert "unauthorized_admin_access" in actions or "forbidden_admin_access" in actions


def test_admin_source_approval_gate_and_user_privacy_controls(client: TestClient):
    # Admin already logged in from previous test
    src_resp = client.post("/api/admin/sources/upload", data={
        "title": "New Skill Voucher Circular",
        "publisher": "Skill Dept Demo",
        "source_url": "https://skillindia.gov.in/",
        "extracted_text": "Special rural digital skill voucher program uniquetoken991",
    })
    assert src_resp.status_code == 200
    src_id = src_resp.json()["id"]
    assert src_resp.json()["approval_status"] == "pending"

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

    # Cannot approve scheme before source is approved
    bad_verify = client.post(f"/api/admin/schemes/{sch_id}/verify", json={"status": "approved"})
    assert bad_verify.status_code == 400

    # Still invisible to public search before approval
    assert client.get("/api/schemes?q=uniquetoken991").json()["count"] == 0

    # Approve source, then approve scheme
    assert client.post(f"/api/admin/sources/{src_id}/approve", json={"status": "approved"}).status_code == 200
    assert client.post(f"/api/admin/schemes/{sch_id}/verify", json={"status": "approved"}).status_code == 200

    # Now visible to citizen search!
    assert client.get("/api/schemes?q=uniquetoken991").json()["count"] == 1

    # Logout admin and test citizen registration consent + account deletion
    client.post("/api/auth/logout")
    no_consent = client.post("/api/auth/register", json={
        "full_name": "Test Citizen",
        "email": "privacy_test@example.com",
        "password": "Password123",
        "consent_given": False,
    })
    assert no_consent.status_code == 400

    ok_reg = client.post("/api/auth/register", json={
        "full_name": "Test Citizen",
        "email": "privacy_test@example.com",
        "password": "Password123",
        "phone": "+91-9999999999",
        "income_category": "below_2.5l",
        "consent_given": True,
    })
    assert ok_reg.status_code == 201
    assert ok_reg.json()["user"]["phone"] == "+91-9999999999"

    del_acc = client.delete("/api/auth/account")
    assert del_acc.status_code == 200
    assert client.get("/api/auth/me").json()["authenticated"] is False
