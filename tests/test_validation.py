from __future__ import annotations

import pytest

from gen_m.models.user import UserRole
from tests.utils import auth_headers

VALID_USER = {"email": "new@example.com", "full_name": "New User", "password": "GoodPass123!"}


@pytest.fixture()
def admin_headers(client, make_user):
    admin, password = make_user("validator@example.com", role=UserRole.ADMIN)
    return auth_headers(client, admin.email, password)


@pytest.mark.parametrize(
    "field,value",
    [
        ("email", "not-an-email"),
        ("full_name", "   "),
        ("password", "short"),
        ("password", "x" * 73),
    ],
)
def test_bad_new_user_rejected(client, admin_headers, field, value):
    payload = {**VALID_USER, field: value}
    response = client.post("/api/v1/users", headers=admin_headers, json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize("payload", [{"password": "short"}, {"email": None}])
def test_bad_user_update_rejected(client, make_user, admin_headers, payload):
    other, _ = make_user("target@example.com")
    response = client.patch(f"/api/v1/users/{other.id}", headers=admin_headers, json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize("name", ["   ", "x" * 101])
def test_bad_department_name_rejected(client, admin_headers, name):
    response = client.post("/api/v1/departments", headers=admin_headers, json={"name": name})
    assert response.status_code == 422


def test_department_name_is_trimmed(client, admin_headers):
    response = client.post(
        "/api/v1/departments", headers=admin_headers, json={"name": "  Networking  "}
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Networking"
