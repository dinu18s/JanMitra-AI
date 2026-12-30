# AI for Citizen — Multilingual AI Government Service Assistant

A full-stack, responsive, multilingual, voice-first citizen service platform built with **FastAPI**, **SQLAlchemy**, **MySQL / SQLite**, **Jinja2**, **ReportLab PDF generation**, and the **Web Speech API**.

> **Demonstration Notice:** Seeded schemes use administrator-approved reference summaries clearly labeled as demonstration data. The platform provides informational guidance only and **never** claims to make official government eligibility decisions or submit official applications.

---

## Key Capabilities

1. **13 Complete Interactive Pages**:
   - Home (`/`), AI Voice Assistant (`/assistant`), Explore Schemes (`/schemes`), Scheme Details (`/schemes/{id}`), Eligibility Guidance (`/eligibility`), Document Checklist (`/checklist`), Application Guidance (`/application-guidance`), My Dashboard (`/dashboard`), Saved Schemes (`/saved`), About Us (`/about`), Contact & Help (`/contact`), Login & Registration (`/auth`), and Role-Protected Admin Dashboard (`/admin`).
2. **Multilingual Voice-First AI Assistant** (English, Telugu, Hindi, Tamil, Kannada, Malayalam, Marathi, Bengali):
   - Mid-conversation language switching, code-mixed input understanding, context retention (never repeats answered fields), Web Speech STT/TTS, microphone noise level monitoring, low-confidence noise prompt, and inline transcript correction.
3. **Strict Grounded RAG & Source Approval Workflow**:
   - Only `approved` information sources and `approved` government schemes are retrieved for citizen search and AI answers.
4. **Eligibility Guidance, Document Checklist & PDF Case Files**:
   - Evaluates published criteria (`Potential match`, `More information required`, `Criteria not matched`), tracks document status (`Available`, `Missing`, `Needs Verification`), and generates downloadable PDFs for checklists, application guides, and Service-Readiness Case Files.
5. **Security & Privacy**:
   - Scrypt password hashing, JWT HttpOnly sessions, Fernet encryption for sensitive fields (`phone`, `income_category`), role-based access control, rate limiting, explicit user consent, Guest Mode, and conversation/account deletion.

---

## Setup & Running Locally

```powershell
# 1. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 2. (Optional) Copy .env.example to .env and configure MySQL or LLM API keys
Copy-Item .env.example .env

# 3. Start the FastAPI server
uvicorn app.main:app --reload --port 8000
```

Open `http://127.0.0.1:8000` in Chrome or Edge for full Web Speech API voice support.

### MySQL Database Setup (Optional)
A complete 17-table MySQL 8.0+ schema is provided in `db/mysql_schema.sql`.
To run against MySQL instead of the default local SQLite database:
1. Run `mysql -u root -p < db/mysql_schema.sql`.
2. Set `DATABASE_URL=mysql+pymysql://citizen_user:citizen_pass@localhost:3306/ai_for_citizen?charset=utf8mb4` in `.env`.

### Optional External LLM API
By default (`LLM_PROVIDER=local`), the grounded multilingual NLP engine runs completely offline using approved database retrieval. To enable Gemini or OpenAI generation grounded with approved scheme context, set `LLM_PROVIDER=gemini` (or `openai`) and `LLM_API_KEY` in `.env`.

---

## Demo Accounts (For Testing)
- **Citizen Account:** `citizen@example.com` / `Citizen@123`
- **Admin Account:** `admin@aiforcitizen.gov.demo` / `Admin@12345`

---

## Running Automated Tests

```powershell
.venv\Scripts\python.exe -m pytest -v
```
