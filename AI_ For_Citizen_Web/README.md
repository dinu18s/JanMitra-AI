# JanMitra AI — Multilingual AI Government Service Assistant

A full-stack, responsive, multilingual, voice-first citizen service platform built with **FastAPI**, **SQLAlchemy**, **MySQL / SQLite**, **Jinja2**, **ReportLab PDF generation**, and the **Web Speech API**.

> **Important Notice:** Seeded schemes use administrator-approved reference summaries clearly labeled as demonstration data. The platform provides informational guidance only and **never** claims to make official government eligibility decisions or submit official applications.

---

## Architecture

- **Frontend (GitHub Pages / Jinja2 Templates):** Responsive HTML5/CSS3/JS UI supporting 8 Indian languages (`en`, `te`, `hi`, `ta`, `kn`, `ml`, `mr`, `bn`), Web Speech STT/TTS, voice navigation, light/dark modes, and accessibility controls.
- **Backend (Python FastAPI):** REST APIs for grounded RAG retrieval, multilingual conversational assistant, eligibility evaluation, document checklists, PDF Case File generation, OCR assistant, ticket tracking, user accounts, and role-based Admin governance.
- **Database (MySQL 8.0+ / SQLite):** Complete 17-table schema in [db/mysql_schema.sql](db/mysql_schema.sql) for users, administrators, schemes, categories, criteria, required documents, approved sources, conversations, messages, service cases, checklists, saved schemes, notifications, feedback/tickets, audit logs, languages, and error logs.

---

## Running Locally

```powershell
# 1. Copy .env.example to .env and set your SECRET_KEY and ADMIN_BOOTSTRAP_PASSWORD
Copy-Item .env.example .env

# 2. Start the FastAPI server
npm run dev
# (or: .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000)
```

Open `http://127.0.0.1:8000` in Chrome or Edge.

### Administrator Setup
Set `ADMIN_BOOTSTRAP_EMAIL` and `ADMIN_BOOTSTRAP_PASSWORD` in `.env` before the first run. If `ADMIN_BOOTSTRAP_PASSWORD` is omitted on first startup, a secure one-time password is generated and printed once to the server console. No admin credentials are ever displayed in the frontend UI.

### MySQL Configuration
1. Create the schema: `mysql -u root -p < db/mysql_schema.sql`
2. Set `DATABASE_URL=mysql+pymysql://citizen_user:citizen_pass@localhost:3306/ai_for_citizen?charset=utf8mb4` in `.env`.

### Deploying Backend (Render / Railway) + Frontend (GitHub Pages)
1. **Frontend:** Hosted automatically on GitHub Pages via `.github/workflows/static.yml` (`index.html`).
2. **Backend:** Deploy this repository to **Render** using `render.yaml` (`pip install -r requirements.txt` → `uvicorn app.main:app --host 0.0.0.0 --port $PORT`) with your MySQL `DATABASE_URL`, `SECRET_KEY`, `ADMIN_BOOTSTRAP_EMAIL`, `ADMIN_BOOTSTRAP_PASSWORD`, and `CORS_ORIGINS=https://dinu18s.github.io`.
3. Open your GitHub Pages site → **Dashboard → FastAPI Backend Connection**, enter your Render URL, and click **Connect**.

---

## Running Automated Tests

```powershell
npm test
# (or: .venv\Scripts\python.exe -m pytest -v)
```
