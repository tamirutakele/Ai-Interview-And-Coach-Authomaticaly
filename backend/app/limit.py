import time

from fastapi import Request
from fastapi.responses import JSONResponse

MAX_TRIES = 5
WAIT_SECONDS = 300
PATHS = {"/start", "/history", "/admin/login"}
tries: dict = {}


async def limit_logins(request: Request, call_next):
    path = request.url.path.rstrip("/")
    if request.method != "POST" or path not in PATHS:
        return await call_next(request)

    key = (request.headers.get("cf-connecting-ip", request.client.host), path)
    now = time.monotonic()
    recent = [t for t in tries.get(key, []) if now - t < WAIT_SECONDS]
    if len(recent) >= MAX_TRIES:
        return JSONResponse({"detail": "Too many attempts. Wait 5 minutes."}, status_code=429)

    tries[key] = recent + [now]
    response = await call_next(request)

    success = ((path == "/start" and response.status_code != 401)
               or (path == "/admin/login" and response.status_code == 303))
    if success and now in tries.get(key, []):
        tries[key].remove(now)
    return response

