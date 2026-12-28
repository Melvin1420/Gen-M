from __future__ import annotations


def _deactivated_user(db_session, make_user):
    user, password = make_user("leaver@example.com")
    user.is_active = False
    db_session.commit()
    return user, password


def test_inactive_user_gets_no_token(client, db_session, make_user):
    user, password = _deactivated_user(db_session, make_user)
    response = client.post(
        "/api/v1/auth/login", data={"username": user.email, "password": password}
    )
    assert response.status_code == 403
    assert "access_token" not in response.json()


def test_inactive_status_hidden_without_password(client, db_session, make_user):
    user, _ = _deactivated_user(db_session, make_user)
    response = client.post(
        "/api/v1/auth/login", data={"username": user.email, "password": "WrongPass123!"}
    )
    assert response.status_code == 401
