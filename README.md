# AI Interview Coach

An AI interview and lesson assessment system: AI questions and follow-ups, voice,
photo capture, scoring, pass/fail (50 by default), certificate with QR code, and an admin page.

## Technology
Python, FastAPI, PostgreSQL, SQLAlchemy, HTML/JavaScript, Groq AI, ReportLab

## Run
1. cd backend
2. python -m venv venv
3. .\venv\Scripts\python.exe -m pip install -r requirements.txt
4. Create .env with DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME,
   OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, ADMIN_PASSWORD
5. .\venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
6. Open http://127.0.0.1:8001 (admin page: /admin)

## Limitations
Runs on one computer. It does not verify identity or detect cheating.
AI scores should be reviewed by a person.

