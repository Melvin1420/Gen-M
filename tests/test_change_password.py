from __future__ import annotations

import pytest

from gen_m.models.user import UserRole
from tests.utils import auth_headers

URL = "/api/v1/auth/password"
NEW = "BrandNewPass456!"


def test_change_password(client, make_user):
    user, password = make_user("changer@example.com")
    headers = auth_headers(client, user.email, password)
    payload = {"current_password": password, "new_password": NEW}

    assert client.post(URL, headers=headers, json=payload).status_code == 200
    login = "/api/v1/auth/login"
    old = client.post(login, data={"username": user.email, "password": password})
    new = client.post(login, data={"username": user.email, "password": NEW})
    assert old.status_code == 401
    assert new.status_code == 200


@pytest.mark.parametrize(
    "current,new,status_code",
    [("WrongPass123!", NEW, 400), (None, None, 400), (None, "short", 422)],
)
def test_change_password_rejected(client, make_user, current, new, status_code):
    user, password = make_user("changer@example.com")
    headers = auth_headers(client, user.email, password)
    payload = {"current_password": current or password, "new_password": new or password}

    assert client.post(URL, headers=headers, json=payload).status_code == status_code


def test_change_password_requires_login(client):
    payload = {"current_password": "x", "new_password": NEW}
    assert client.post(URL, json=payload).status_code == 401


def test_password_change_signs_out_other_sessions(client, make_user):
    user, password = make_user("changer@example.com")
    other = auth_headers(client, user.email, password)
    mine = auth_headers(client, user.email, password)
    payload = {"current_password": password, "new_password": NEW}

    response = client.post(URL, headers=mine, json=payload)
    fresh = {"Authorization": f"Bearer {response.json()['access_token']}"}

    assert client.get("/api/v1/auth/me", headers=other).status_code == 401
    assert client.get("/api/v1/auth/me", headers=fresh).status_code == 200


def test_admin_reset_signs_the_user_out(client, make_user):
    admin, admin_password = make_user("boss@example.com", role=UserRole.ADMIN)
    user, password = make_user("changer@example.com")
    session = auth_headers(client, user.email, password)

    response = client.patch(
        f"/api/v1/users/{user.id}",
        headers=auth_headers(client, admin.email, admin_password),
        json={"password": NEW},
    )

    assert response.status_code == 200
    assert client.get("/api/v1/auth/me", headers=session).status_code == 401
