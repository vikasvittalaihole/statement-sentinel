import hashlib
import hmac
import logging
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import SessionLocal
from app.models import LoginToken, User, UserSession
from app.ratelimit import hit

router = APIRouter(prefix="/auth")
log = logging.getLogger("auth")

LINK_TTL = timedelta(minutes=15)
IDLE_TTL = timedelta(minutes=60)
MAX_TTL = timedelta(days=7)


def now() -> datetime:
    return datetime.now(UTC)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def csrf_for(session_token: str) -> str:
    key = get_settings().secret_key.encode()
    return hmac.new(key, session_token.encode(), "sha256").hexdigest()


def require_csrf(
    session: str | None = Cookie(default=None),
    x_csrf_token: str | None = Header(default=None),
) -> None:
    if not session or not x_csrf_token or not hmac.compare_digest(x_csrf_token, csrf_for(session)):
        raise HTTPException(403, "Missing or invalid CSRF token.")


def get_db():
    with SessionLocal() as db:
        yield db


class LinkRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+$")


class VerifyRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)


@router.post("/request-link", status_code=202)
def request_link(body: LinkRequest, request: Request, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    hit(f"rl:link:ip:{request.client.host}", 10, 900)
    hit(f"rl:link:email:{digest(email)}", 3, 900)
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email)
        db.add(user)
        db.flush()
    token = secrets.token_urlsafe(32)
    db.add(LoginToken(user_id=user.id, token_hash=digest(token), expires_at=now() + LINK_TTL))
    db.commit()
    if get_settings().app_env == "local":
        log.warning("LOCAL ONLY magic link for %s: /verify?token=%s", email, token)
    return {"status": "sent"}


@router.post("/verify")
def verify(body: VerifyRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    hit(f"rl:verify:ip:{request.client.host}", 20, 900)
    user_id = db.scalar(
        update(LoginToken)
        .where(
            LoginToken.token_hash == digest(body.token),
            LoginToken.used_at.is_(None),
            LoginToken.expires_at > now(),
        )
        .values(used_at=now())
        .returning(LoginToken.user_id)
    )
    if user_id is None:
        raise HTTPException(400, "This link is invalid or has expired.")
    session_token = secrets.token_urlsafe(32)
    db.add(UserSession(
        user_id=user_id, token_hash=digest(session_token),
        last_seen_at=now(), expires_at=now() + MAX_TTL,
    ))
    db.commit()
    response.set_cookie(
        "session", session_token, max_age=int(MAX_TTL.total_seconds()),
        httponly=True, secure=get_settings().app_env != "local", samesite="lax", path="/",
    )
    return {"status": "signed_in", "csrf_token": csrf_for(session_token)}


def current_user(session: str | None = Cookie(default=None), db: Session = Depends(get_db)) -> User:
    row = db.scalar(select(UserSession).where(UserSession.token_hash == digest(session))) if session else None
    t = now()
    if row is None or row.expires_at <= t or t - row.last_seen_at > IDLE_TTL:
        raise HTTPException(401, "Not signed in.")
    row.last_seen_at = t
    db.commit()
    return db.get(User, row.user_id)


@router.get("/me")
def me(user: User = Depends(current_user), session: str | None = Cookie(default=None)):
    return {"email": user.email, "csrf_token": csrf_for(session)}


@router.post("/logout", status_code=204, dependencies=[Depends(require_csrf)])
def logout(response: Response, session: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    if session:
        db.execute(delete(UserSession).where(UserSession.token_hash == digest(session)))
        db.commit()
    response.delete_cookie("session", path="/")