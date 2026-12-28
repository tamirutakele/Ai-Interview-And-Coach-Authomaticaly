# AI Interview Coach

An AI-powered interview system that asks questions, listens to or accepts typed answers, evaluates responses, and generates a certificate for candidates who pass.

## Screenshots

_Add the interview and certificate screenshots to the repository's `docs/images/` folder, then embed them here._

## Main Features

- AI-generated interview questions and answer-based follow-up questions.
- Spoken questions, microphone input, and typed answers.
- Candidate camera and photo capture with consent.
- Automatic AI evaluation, feedback, and score out of 100.
- Skill scores for technical knowledge, accuracy, clarity, problem solving, and completeness.
- Automatic PASS/FAIL result.
- PDF certificate with candidate photo, certificate ID, and QR verification.
- Candidate history and admin pages.

## Technology

Python · FastAPI · PostgreSQL · SQLAlchemy · OpenAI-compatible AI API · HTML · CSS · JavaScript · ReportLab · QR Code

## How It Works

1. Candidate registers and selects an interview field.
2. The system generates questions for that field.
3. The candidate answers by speaking or typing.
4. The AI asks follow-up questions based on previous answers.
5. The AI evaluates the answers and calculates the final score.
6. The system displays PASS or FAIL.
7. Passing candidates can download a photo certificate with a QR verification code.

## Run Locally (Windows)

**Requirements:** Python 3.10+, PostgreSQL, and an AI API key for live evaluation.

```powershell
git clone https://github.com/tamirutakele/Ai-Interview-And-Coach-Authomaticaly.git
cd Ai-Interview-And-Coach-Authomaticaly/backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the `backend` folder:

```env
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ai_interview

OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=your_provider_endpoint
OPENAI_MODEL=your_model_name

PASS_SCORE=50
ADMIN_PASSWORD=change_this_password
```

Start the server:

```powershell
python -m uvicorn app.main:app --reload --port 8001
```

Open **http://127.0.0.1:8001**. The admin page is at **/admin** and the health check is at **/health**.

## Important Notes

- Without an AI API key, the app runs in demo mode; demo scores are not real AI evaluations and demo certificates are marked invalid.
- The default pass threshold is 50; the current code passes candidates only when their score is greater than the threshold.
- The system captures a photo only after the candidate consents. It does not perform face identity verification or cheating detection.
- AI scores can be imperfect and should not be used as the sole basis for high-stakes hiring decisions.
- Keep database credentials and API keys private. Use HTTPS when deploying publicly.

## Author

**Tamiru Takele** · [GitHub](https://github.com/tamirutakele)
