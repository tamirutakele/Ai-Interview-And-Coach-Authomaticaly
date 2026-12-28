import asyncio
import hashlib
import hmac
import html
import os
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Candidate, Interview

router = APIRouter(prefix="/history")

STYLE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>My history</title>
<style>
body{margin:0;padding:24px;min-height:100vh;background:#0b1230;color:#eef4ff;font:15px "Segoe UI",sans-serif}
main{max-width:700px;margin:auto}
input{box-sizing:border-box;width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #3b5bb5;background:#08122b;color:#fff}
button{padding:10px 22px;border:0;border-radius:20px;background:#1463e8;color:#fff;font-weight:bold;cursor:pointer}
table{width:100%;border-collapse:collapse}th,td{padding:10px;text-align:left;border-bottom:1px solid #2b3d85}
a{color:#8fb8ff}
</style>"""


def page(body: str) -> HTMLResponse:
    return HTMLResponse(f'{STYLE}<main>{body}<p><a href="/">Back to interview</a></p></main>')


def form(error: str = "") -> HTMLResponse:
    return page(f"""<h1>My history</h1><p style="color:#fca5a5">{error}</p>
<form method="post" action="/history">
<input name="email" type="email" placeholder="Email" required>
<input name="password" type="password" placeholder="Password" required>
<button>Show my results</button></form>""")


def password_ok(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split(":")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex),
                            n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)


@router.get("", response_class=HTMLResponse)
def ask_login():
    return form()


@router.post("", response_class=HTMLResponse)
async def show(request: Request, db: Session = Depends(get_db)):
    data = parse_qs((await request.body()).decode())
    email = data.get("email", [""])[0].strip().lower()
    password = data.get("password", [""])[0]
    person = db.scalar(select(Candidate).where(Candidate.email == email))
    if not person or not password_ok(password, person.password_hash):
        await asyncio.sleep(1)
        return form("Wrong email or password")

    pass_score = int(os.getenv("PASS_SCORE", "50"))
    items = db.scalars(select(Interview).where(Interview.candidate_id == person.id))
    rows = ""
    for item in items:
        if item.score is None:
            score, result = "-", "Not finished"
        elif item.score > pass_score:
            score = f"{item.score}%"
            result = f'<a href="/certificates/{item.id}">Passed: certificate</a>'
        else:
            score, result = f"{item.score}%", "Failed"
        rows += (f"<tr><td>{html.escape(item.field)}</td><td>{score}</td><td>{result}</td>"
                 f"<td>{html.escape(item.feedback or '-')}</td></tr>")
    return page(f"<h1>{html.escape(person.full_name)}</h1><table><tr><th>Job</th>"
                f"<th>Score</th><th>Result</th><th>Feedback</th></tr>{rows}</table>")
