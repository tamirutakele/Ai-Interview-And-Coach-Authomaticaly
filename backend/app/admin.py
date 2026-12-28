import asyncio
import csv
import hashlib
import hmac
import html
import io
import os
import secrets
import time
from urllib.parse import parse_qs, urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Candidate, Interview

router = APIRouter(prefix="/admin")
SECRET = secrets.token_bytes(32)
PASS_SCORE = int(os.getenv("PASS_SCORE", "50"))  # pass means above this

STYLE = """<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin</title><style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;padding:24px;background:radial-gradient(at 10% 0,#1c2a6b,#070b1f 60%);color:#eef4ff;font:15px/1.5 "Segoe UI",sans-serif}
main{max-width:1200px;margin:auto}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:18px 0}
.stat,.panel,.login{background:#101a44;border:1px solid #2b3d85;border-radius:18px;padding:18px}
.stat b{display:block;font-size:34px}
.login{max-width:360px;margin:12vh auto;text-align:center}
.login-back{display:inline-block;margin-bottom:8px;color:#cfe0ff;text-decoration:none}
.login-back:hover{text-decoration:underline}
input{width:100%;padding:12px;margin:6px 0;border-radius:12px;border:1px solid #3b5bb5;background:#08122b;color:#fff;font:inherit}
button,.btn{display:inline-block;padding:10px 20px;border:0;border-radius:30px;background:linear-gradient(90deg,#1463e8,#7655ff);color:#fff;font:bold 14px "Segoe UI",sans-serif;text-decoration:none;cursor:pointer}
.tabs a{display:inline-block;margin:10px 6px 10px 0;padding:6px 16px;border-radius:20px;border:1px solid #3b5bb5;color:#cfe0ff;text-decoration:none}
.tabs a.on{background:#1463e8;color:#fff}
.wrap{overflow-x:auto}table{width:100%;border-collapse:collapse}
th{text-align:left;color:#9fb0e0;font-weight:600}th,td{padding:12px;border-bottom:1px solid #24346f}
tbody tr:hover{background:#17245a}
img,.none{width:52px;height:52px;border-radius:50%;object-fit:cover;background:#24346f;display:grid;place-content:center}
progress{width:90px;accent-color:#27e5a4}
.badge{padding:4px 12px;border-radius:20px;white-space:nowrap}
.pass{background:#0f5132;color:#a7f3d0}.fail{background:#6b1d2a;color:#fecdd3}.open{background:#5c4310;color:#fde68a}
a{color:#8fb8ff}
</style>"""


def sign(expires: str) -> str:
    return hmac.new(SECRET, expires.encode(), hashlib.sha256).hexdigest()


def logged_in(request: Request) -> bool:
    expires, _, signature = request.cookies.get("admin", "").partition(".")
    return (expires.isdecimal() and int(expires) > time.time()
            and hmac.compare_digest(signature.encode(), sign(expires).encode()))


def check_admin(request: Request):
    if not logged_in(request):
        raise HTTPException(401, "Please sign in at /admin")


def login_page(error: str = "") -> HTMLResponse:
    return HTMLResponse(f"""<!doctype html>{STYLE}
<form class="login" method="post" action="/admin/login">
<p style="text-align:left;margin:0 0 8px"><a class="login-back" href="/">← Back to interview</a></p>
<h2>🔐 Admin login</h2><p style="color:#fca5a5">{error}</p>
<input name="email" type="email" placeholder="Admin email" required>
<input name="password" type="password" placeholder="Password" required>
<p><button>Sign in</button></p></form>""")


def all_rows(db: Session):
    query = (select(Interview, Candidate)
             .join(Candidate, Candidate.id == Interview.candidate_id)
             .order_by(Interview.score.desc().nulls_last(), Candidate.full_name))
    return db.execute(query).all()


def status_of(item: Interview) -> str:
    if item.score is None:
        return "open"
    return "pass" if item.score > PASS_SCORE else "fail"


LABELS = {"pass": "Passed", "fail": "Failed", "open": "Not finished"}


@router.post("/login")
async def login(request: Request):
    form = parse_qs((await request.body()).decode())
    email = form.get("email", [""])[0].strip().lower()
    password = form.get("password", [""])[0]
    good_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    good_password = os.getenv("ADMIN_PASSWORD", "")
    ok = (good_email and good_password
          and hmac.compare_digest(email.encode(), good_email.encode())
          and hmac.compare_digest(password.encode(), good_password.encode()))
    if not ok:
        await asyncio.sleep(1)  # slows down password guessing
        return login_page("Wrong email or password")
    expires = str(int(time.time()) + 3600)
    response = RedirectResponse("/admin", status_code=303)
    response.set_cookie("admin", f"{expires}.{sign(expires)}", max_age=3600,
                        httponly=True, samesite="strict", path="/admin")
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse("/admin", status_code=303)
    response.delete_cookie("admin", path="/admin")
    return response


@router.get("", response_class=HTMLResponse)
def dashboard(request: Request, q: str = "", status: str = "",
              db: Session = Depends(get_db)):
    if not logged_in(request):
        return login_page()
    everything = all_rows(db)
    scores = [item.score for item, _ in everything if item.score is not None]
    average = round(sum(scores) / len(scores)) if scores else 0
    passed = sum(status_of(item) == "pass" for item, _ in everything)
    stats = [("Interviews", len(everything)), ("Passed", passed),
             ("Average score", f"{average}%"),
             ("Candidates", len({person.id for _, person in everything}))]
    cards = "".join(f'<div class="stat">{name}<b>{value}</b></div>' for name, value in stats)

    tabs = ""
    for key, label in [("", "All"), *LABELS.items()]:
        link = html.escape("/admin?" + urlencode({"q": q, "status": key}))
        tabs += f'<a class="{"on" if key == status else ""}" href="{link}">{label}</a>'

    rows = ""
    for item, person in everything:
        state = status_of(item)
        text = f"{person.full_name} {person.email} {item.field}".lower()
        if q.lower() not in text or (status and status != state):
            continue
        photo = (f'<img src="/admin/photo/{item.id}" alt="">' if item.photo
                 else '<span class="none">👤</span>')
        score = ("-" if item.score is None else
                 f'<progress max="100" value="{item.score}"></progress> {item.score}%')
        link = (f'<a href="/certificates/{item.id}" target="_blank">Open</a>'
                if state == "pass" else "-")
        rows += (f"<tr><td>{photo}</td><td><b>{html.escape(person.full_name)}</b><br>"
                 f"<small>{html.escape(person.email)}</small></td>"
                 f"<td>{html.escape(item.field)}</td><td>{score}</td>"
                 f'<td><span class="badge {state}">{LABELS[state]}</span></td><td>{link}</td></tr>')
    rows = rows or '<tr><td colspan="6">No interviews match.</td></tr>'

    return f"""<!doctype html>{STYLE}<main>
<div class="top"><h1>📊 Admin dashboard</h1>
<span><a class="btn" href="/admin/answers">Answers</a> <a class="btn" href="/admin/candidates">Candidates</a> <a class="btn" href="/admin/export">Download CSV</a>
<a class="btn" href="/admin/logout">Logout</a></span></div>
<div class="cards">{cards}</div>
<div class="panel"><form>
<input name="q" value="{html.escape(q)}" placeholder="Search name, email or job, then press Enter">
<input type="hidden" name="status" value="{html.escape(status)}"></form>
<div class="tabs">{tabs}</div>
<div class="wrap"><table><thead><tr><th>Photo</th><th>Candidate</th><th>Job</th><th>Score</th>
<th>Result</th><th>Certificate</th></tr></thead><tbody>{rows}</tbody></table></div></div></main>"""


@router.get("/photo/{code}", dependencies=[Depends(check_admin)])
def photo(code: str, db: Session = Depends(get_db)):
    item = db.get(Interview, code)
    if not item or not item.photo:
        raise HTTPException(404, "No photo")
    return Response(item.photo, media_type="image/jpeg")


@router.get("/export", dependencies=[Depends(check_admin)])
def export(db: Session = Depends(get_db)):
    def safe(value: str) -> str:  # stops Excel running text as a formula
        return "'" + value if value.startswith(("=", "+", "-", "@")) else value

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Email", "Job", "Score", "Result"])
    for item, person in all_rows(db):
        writer.writerow([safe(person.full_name), safe(person.email), safe(item.field),
                         item.score, LABELS[status_of(item)]])
    return Response(output.getvalue().encode("utf-8-sig"), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=results.csv"})


@router.get("/answers", response_class=HTMLResponse, dependencies=[Depends(check_admin)])
def answers_page(db: Session = Depends(get_db)):
    blocks = ""
    for item, person in all_rows(db):
        pairs = ""
        for number, question in enumerate(item.questions, 1):
            given = item.answers[number - 1] if number <= len(item.answers) else "Not answered"
            pairs += (f"<p><b>{number}. {html.escape(str(question))}</b><br>"
                      f"{html.escape(str(given))}</p>")
        score = "-" if item.score is None else f"{item.score}%"
        blocks += (f'<details class="panel" style="margin-bottom:10px">'
                   f"<summary>{html.escape(person.full_name)} | {html.escape(item.field)} | "
                   f"{score} | {LABELS[status_of(item)]}</summary>"
                   f"<p>AI feedback: {html.escape(item.feedback or 'None yet')}</p>"
                   f"{pairs}</details>")
    return f"""<!doctype html>{STYLE}<main>
<div class="top"><h1>📝 Answer review</h1><a class="btn" href="/admin">Back</a></div>
{blocks or "<p>No interviews yet.</p>"}</main>"""


from sqlalchemy import delete


@router.get("/candidates", response_class=HTMLResponse, dependencies=[Depends(check_admin)])
def candidates_page(db: Session = Depends(get_db)):
    rows = ""
    for person in db.scalars(select(Candidate).order_by(Candidate.full_name)):
        rows += (f"<tr><td>{html.escape(person.full_name)}</td>"
                 f"<td>{html.escape(person.email)}</td><td>"
                 f'<form method="post" action="/admin/candidates/{person.id}/delete">'
                 f'<label><input type="checkbox" required style="width:auto"> Yes, delete</label> '
                 f"<button>Delete</button></form></td></tr>")
    return f"""<!doctype html>{STYLE}<main>
<div class="top"><h1>👥 Candidates</h1><a class="btn" href="/admin">Back</a></div>
<p>Deleting removes the account, interviews and photos. It cannot be undone.</p>
<div class="panel wrap"><table><tr><th>Name</th><th>Email</th><th>Delete</th></tr>{rows}</table></div></main>"""


@router.post("/candidates/{person_id}/delete", dependencies=[Depends(check_admin)])
def delete_candidate(person_id: int, db: Session = Depends(get_db)):
    db.execute(delete(Interview).where(Interview.candidate_id == person_id))
    db.execute(delete(Candidate).where(Candidate.id == person_id))
    db.commit()
    return RedirectResponse("/admin/candidates", status_code=303)

