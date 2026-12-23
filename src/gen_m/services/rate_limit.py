from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from gen_m.core.config import settings
from gen_m.models.login_attempt import LoginAttempt


def _utcnow() -> datetime:
    # Columns are naive DateTime holding UTC, like the rest of the schema.
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _window() -> timedelta:
    return timedelta(minutes=settings.login_window_minutes)


def normalize_email(email: str) -> str:
    return email.strip().lower()[:255]


def seconds_until_unlocked(db: Session, email: str, ip_address: str) -> int:
    """Return 0 if a login attempt is allowed, else seconds until it is."""
    now = _utcnow()
    count, oldest = db.execute(
        select(func.count(), func.min(LoginAttempt.attempted_at)).where(
            LoginAttempt.email == email,
            LoginAttempt.ip_address == ip_address,
            LoginAttempt.attempted_at > now - _window(),
        )
    ).one()
    if count < settings.login_max_attempts or oldest is None:
        return 0
    return max(1, math.ceil((oldest + _window() - now).total_seconds()))


def record_failure(db: Session, email: str, ip_address: str) -> None:
    db.add(LoginAttempt(email=email, ip_address=ip_address))
    # Housekeeping: drop everything older than the window so the table stays small.
    db.execute(delete(LoginAttempt).where(LoginAttempt.attempted_at <= _utcnow() - _window()))
    db.commit()


def clear_failures(db: Session, email: str, ip_address: str) -> None:
    db.execute(
        delete(LoginAttempt).where(
            LoginAttempt.email == email, LoginAttempt.ip_address == ip_address
        )
    )
    db.commit()
