from __future__ import annotations

import pytest

from tests.utils import auth_headers

URL = "/api/v1/auth/password"
NEW = "BrandNewPass456!"


def test_change_password(client, make_user):
    user, password = make_user("changer@example.com")
    headers = auth_headers(client, user.email, password)
    payload = {"current_password": password, "new_password": NEW}

    assert client.post(URL, headers=headers, json=payload).status_code == 204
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
