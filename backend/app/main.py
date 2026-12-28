import hashlib
import html
import os
import secrets
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import ai, certificate
from .database import Base, create_database, engine, get_db
from .models import Candidate, Interview

PASS_SCORE = int(os.getenv("PASS_SCORE", "50"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_database()
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="AI Interview Coach", lifespan=lifespan)


class Start(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    field: str = Field(min_length=2, max_length=100)


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=3000)


def hash_password(password: str, salt: bytes) -> str:
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}:{digest.hex()}"


def open_interview(code: str, db: Session) -> Interview:
    item = db.get(Interview, code)
    if not item or item.score is not None:
        raise HTTPException(400, "Interview not found or already finished")
    return item


@app.get("/")
def page():
    return FileResponse(os.path.join(os.path.dirname(__file__), "modern.html"))


@app.get("/health")
def health():
    return {"status": "running"}


@app.post("/start")
def start(data: Start, db: Session = Depends(get_db)):
    email = data.email.lower()
    person = db.scalar(select(Candidate).where(Candidate.email == email))
    if person:
        salt = bytes.fromhex(person.password_hash.split(":")[0])
        if not secrets.compare_digest(hash_password(data.password, salt), person.password_hash):
            raise HTTPException(401, "Wrong password for this email")
    else:
        person = Candidate(full_name=data.full_name, email=email,
                           password_hash=hash_password(data.password, secrets.token_bytes(16)))
        db.add(person)
        db.commit()
    item = Interview(id=str(uuid.uuid4()), candidate_id=person.id, field=data.field,
                     questions=ai.make_questions(data.field), answers=[])
    db.add(item)
    db.commit()
    return {"id": item.id, "question": item.questions[0]}


@app.post("/interviews/{code}/photo")
async def save_photo(code: str, request: Request, consent: bool = False,
                     db: Session = Depends(get_db)):
    item = open_interview(code, db)
    photo = await request.body()
    if not consent:
        raise HTTPException(400, "Consent is required")
    if not photo.startswith(b"\xff\xd8") or len(photo) > 2_000_000:
        raise HTTPException(400, "Send a JPEG photo under 2 MB")
    item.photo = photo
    db.commit()
    return {"saved": True}


@app.post("/interviews/{code}/answer")
def answer(code: str, data: Answer, db: Session = Depends(get_db)):
    item = open_interview(code, db)
    index = len(item.answers)
    questions = list(item.questions)
    answers = item.answers + [data.answer]
    if index % 2 == 0:  # a main question gets one follow-up
        questions.insert(index + 1, ai.follow_up(questions[index], data.answer))
    item.questions, item.answers = questions, answers

    if len(answers) < len(questions):
        db.commit()
        return {"done": False, "question": questions[len(answers)]}

    result = ai.evaluate(item.field, list(zip(questions, answers)))
    item.score, item.feedback = result["score"], result["feedback"]
    db.commit()
    person = db.get(Candidate, item.candidate_id)
    return {"done": True, "passed": item.score > PASS_SCORE,
            "full_name": person.full_name, "lesson": item.field, **result}


def passed_interview(code: str, db: Session):
    item = db.get(Interview, code)
    if not item or item.score is None or item.score <= PASS_SCORE:
        raise HTTPException(404, "No valid certificate with this ID")
    return item, db.get(Candidate, item.candidate_id)


@app.get("/certificates/{code}")
def download(code: str, request: Request, db: Session = Depends(get_db)):
    item, person = passed_interview(code, db)
    pdf = certificate.build(person.full_name, item.field, item.score, code,
                            f"{request.base_url}verify/{code}", item.photo, ai.demo())
    return Response(pdf, media_type="application/pdf")


@app.get("/verify/{code}", response_class=HTMLResponse)
def verify(code: str, db: Session = Depends(get_db)):
    item, person = passed_interview(code, db)
    demo = " (DEMO, not valid)" if ai.demo() else ""
    return (f"<h2>Verified{demo}</h2><p>{html.escape(person.full_name)}, "
            f"{html.escape(item.field)}, {item.score}%</p>")
from .admin import router
app.include_router(router)

from .history import router as history_router
app.include_router(history_router)

from .cv import router as cv_router
app.include_router(cv_router)

from .limit import limit_logins
app.middleware('http')(limit_logins)

from .mailer import router as mail_router
app.include_router(mail_router)

