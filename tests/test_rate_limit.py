from __future__ import annotations

from datetime import datetime, timedelta, timezone

from gen_m.core.config import settings
from gen_m.models.login_attempt import LoginAttempt

LOGIN_URL = "/api/v1/auth/login"


def _attempt(client, email: str, password: str):
    return client.post(LOGIN_URL, data={"username": email, "password": password})


def test_locked_out_after_max_failures(client, make_user):
    user, password = make_user("lock@example.com")
    for _ in range(settings.login_max_attempts):
        assert _attempt(client, user.email, "wrong").status_code == 401

    blocked = _attempt(client, user.email, password)  # even the right password
    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) > 0


def test_success_resets_the_counter(client, make_user):
    user, password = make_user("reset@example.com")
    for _ in range(settings.login_max_attempts - 1):
        assert _attempt(client, user.email, "wrong").status_code == 401
    assert _attempt(client, user.email, password).status_code == 200
    for _ in range(settings.login_max_attempts - 1):
        assert _attempt(client, user.email, "wrong").status_code == 401


def test_other_accounts_are_unaffected(client, make_user):
    victim, _ = make_user("victim@example.com")
    other, other_password = make_user("other@example.com")
    for _ in range(settings.login_max_attempts):
        _attempt(client, victim.email, "wrong")
    assert _attempt(client, victim.email, "wrong").status_code == 429
    assert _attempt(client, other.email, other_password).status_code == 200


def test_unknown_email_is_throttled_too(client):
    for _ in range(settings.login_max_attempts):
        assert _attempt(client, "ghost@example.com", "x").status_code == 401
    assert _attempt(client, "ghost@example.com", "x").status_code == 429


def test_email_case_does_not_bypass_limit(client, make_user):
    user, _ = make_user("case@example.com")
    for _ in range(settings.login_max_attempts):
        _attempt(client, user.email, "wrong")
    assert _attempt(client, "CASE@Example.com", "wrong").status_code == 429


def test_old_failures_expire(client, make_user, db_session):
    user, _ = make_user("expired@example.com")
    long_ago = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
        minutes=settings.login_window_minutes + 1
    )
    for _ in range(settings.login_max_attempts):
        db_session.add(
            LoginAttempt(email=user.email, ip_address="testclient", attempted_at=long_ago)
        )
    db_session.commit()
    assert _attempt(client, user.email, "wrong").status_code == 401
