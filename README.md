# AI Interview Coach

An AI-powered interview practice and assessment system. Candidates enter their details, choose an interview field, answer questions by speaking or typing, and receive an AI-generated assessment. Candidates who pass can download a certificate containing their photo and a QR code for verification.

## Features

- **AI-generated interview questions:** creates questions based on the candidate's selected field.
- **Contextual follow-up questions:** after a main question, the interviewer generates a follow-up based on the candidate's answer.
- **Voice-enabled interview:** the browser can read questions aloud and speech recognition can convert spoken answers into text. Candidates can also type answers.
- **Camera and photo capture:** requests camera access, captures a candidate photo, and stores it with the interview after consent.
- **Automatic assessment:** evaluates answers and returns an overall score from 0–100 with feedback.
- **Skill breakdown:** displays technical knowledge, answer accuracy, communication clarity, problem solving, and answer completeness.
- **Pass/fail result:** the default pass threshold is 50; a candidate passes only when the score is greater than the configured threshold.
- **PDF certificate:** successful candidates can download a certificate containing their name, interview field, score, captured photo, certificate ID, and QR verification code.
- **Certificate verification:** the QR code opens the certificate verification endpoint.
- **Candidate history and administration:** includes history, CV, email, and admin routes.

## Screenshots

The interview screen is designed with the candidate camera and animated AI interviewer side by side, plus a live assessment panel. The results view displays the pass/fail decision, written feedback, and the certificate.

## How the system works

1. **Candidate registration:** the candidate enters their name, email, password, and interview field.
2. **Question preparation:** the backend creates an interview and generates questions for the selected field.
3. **Camera/photo capture:** the browser requests camera permission and captures a photo. The candidate must agree to photo capture and AI processing before starting.
4. **Interview conversation:** the AI interviewer speaks each question. The candidate responds using the microphone or text box.
5. **Follow-up:** after each main question, the system creates a follow-up question based on the candidate's previous answer.
6. **Evaluation:** after all questions are answered, the AI evaluates the answers and returns an overall score, feedback, and five skill scores.
7. **Result:** the system compares the score with the configured pass threshold and displays PASS or FAIL.
8. **Certificate:** if the candidate passes, the system generates a PDF certificate with the saved photo and a QR code linked to the verification page.

## Technology stack

| Area | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Database | PostgreSQL |
| Database access | SQLAlchemy, psycopg |
| AI integration | OpenAI-compatible API client (configured through environment variables; supports a compatible provider such as Groq) |
| Frontend | HTML, CSS, JavaScript |
| Voice | Browser SpeechSynthesis and SpeechRecognition APIs |
| Camera | Browser MediaDevices API |
| PDF certificate | ReportLab |
| QR code | qrcode |

## Project structure

```text
Ai-Interview-And-Coach-Authomaticaly/
└── backend/
    ├── app/
    │   ├── main.py           # FastAPI app and interview endpoints
    │   ├── ai.py             # Question generation, follow-ups, and evaluation
    │   ├── certificate.py    # PDF certificate and QR code generation
    │   ├── database.py       # PostgreSQL connection and database setup
    │   ├── modern.html       # Interview interface
    │   ├── admin.py          # Admin routes
    │   ├── history.py        # Candidate interview history
    │   ├── cv.py             # CV-related routes
    │   ├── limit.py          # Login rate limiting
    │   └── mailer.py         # Email routes
    └── requirements.txt
```

## Requirements

- Python 3.10 or newer
- PostgreSQL
- An AI API key from an OpenAI-compatible provider for live AI question generation and evaluation
- A modern browser with camera and microphone permissions

## Setup and run (Windows PowerShell)

1. Clone the repository and enter the backend folder:

   ```powershell
   git clone https://github.com/tamirutakele/Ai-Interview-And-Coach-Authomaticaly.git
   cd Ai-Interview-And-Coach-Authomaticaly/backend
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Create a `.env` file inside `backend` and configure your PostgreSQL and AI provider:

   ```env
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=ai_interview

   OPENAI_API_KEY=your_ai_api_key
   OPENAI_BASE_URL=https://your-openai-compatible-provider-endpoint
   OPENAI_MODEL=your_model_name

   PASS_SCORE=50
   ADMIN_PASSWORD=change_this_admin_password
   ```

   Use the base URL and model name supplied by your AI provider. Keep the `.env` file private and do not commit API keys or passwords to GitHub.

5. Start the application:

   ```powershell
   python -m uvicorn app.main:app --reload --port 8001
   ```

6. Open the application:

   - Interview application: http://127.0.0.1:8001
   - Admin page: http://127.0.0.1:8001/admin
   - Health check: http://127.0.0.1:8001/health

The application creates the configured PostgreSQL database (if it does not exist) and its tables when it starts. Ensure PostgreSQL is running and the configured database user has permission to create databases.

## Demo mode

If `OPENAI_API_KEY` is not configured, the application uses built-in demo questions and follow-ups. **Demo mode does not perform a real AI assessment**: it assigns 100 when all submitted answers are non-empty (otherwise 0), and the feedback identifies demo mode. Demo certificates are marked as not valid. Configure a working AI API key and model to use live AI question generation and evaluation.

## Configuration

- `PASS_SCORE`: pass threshold; defaults to `50`. The pass condition is score **greater than** this value.
- `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`: PostgreSQL connection settings.
- `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`: AI provider settings.
- `ADMIN_PASSWORD`: admin access configuration.

## Privacy, security, and limitations

- The candidate must consent to photo capture and sending answers to an AI service.
- The captured photo is stored with the interview and may appear on a passing certificate.
- The system does **not** perform face identity verification or cheating detection.
- Browser speech recognition availability depends on the browser and operating system. If speech recognition is unavailable, the candidate can type answers.
- AI-generated scores and feedback can be imperfect. Treat results as interview-practice guidance and have a qualified person review high-stakes decisions.
- Use HTTPS when deploying outside localhost so browser camera and microphone access work securely.
- Protect the `.env` file, database credentials, candidate photos, and personal information.

## Author

**Tamiru Takele**  
GitHub: https://github.com/tamirutakele

---

If you find this project useful, consider giving the repository a star.
