import os
import smtplib
import time
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from . import ai, certificate
from .database import get_db
from .models import Candidate, Interview

router = APIRouter()
last_sent: dict = {}


def send_pdf(to: str, name: str, pdf: bytes):
    sender = os.getenv("SMTP_EMAIL", "")
    password = os.getenv("SMTP_PASSWORD", "").replace(" ", "")
    if not sender or not password:
        raise HTTPException(400, "Email is not set up in .env")
    message = EmailMessage()
    message["From"], message["To"] = sender, to
    message["Subject"] = "Your AI Interview Coach certificate"
    message.set_content(f"Hello {name},\n\nCongratulations! Your certificate is attached.")
    message.add_attachment(pdf, maintype="application", subtype="pdf",
                           filename="certificate.pdf")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
            server.login(sender, password)
            server.send_message(message)
    except (smtplib.SMTPException, OSError) as error:
        print("Email error:", error)
        raise HTTPException(502, "Email not sent. Check the terminal.")


@router.post("/certificates/{code}/email")
def email_certificate(code: str, request: Request, db: Session = Depends(get_db)):
    item = db.get(Interview, code)
    if not item or item.score is None or item.score <= int(os.getenv("PASS_SCORE", "50")):
        raise HTTPException(404, "No valid certificate")
    if time.monotonic() - last_sent.get(code, -300) < 300:
        raise HTTPException(429, "Already sent. Wait 5 minutes.")
    person = db.get(Candidate, item.candidate_id)
    pdf = certificate.build(person.full_name, item.field, item.score, code,
                            f"{request.base_url}verify/{code}", item.photo, ai.demo())
    send_pdf(person.email, person.full_name, pdf)
    last_sent[code] = time.monotonic()
    return {"sent": True}
