from __future__ import annotations

import pytest

from gen_m.models.department import Department
from gen_m.models.user import UserRole
from tests.utils import auth_headers


@pytest.fixture()
def thread(client, db_session, make_user):
    """An employee's ticket, with headers for that employee and for an admin."""
    department = Department(name="Support")
    db_session.add(department)
    db_session.commit()

    def headers(email, role):
        user, password = make_user(email, role=role, department_id=department.id)
        return auth_headers(client, user.email, password)

    employee = headers("worker@example.com", UserRole.EMPLOYEE)
    admin = headers("admin@example.com", UserRole.ADMIN)
    ticket = client.post(
        "/api/v1/tickets",
        headers=employee,
        json={
            "title": "VPN down",
            "description": "Cannot connect",
            "category": "Network",
            "department_id": department.id,
        },
    ).json()
    return employee, admin, f"/api/v1/tickets/{ticket['id']}/messages"


def test_internal_note_is_hidden_from_employee(client, thread):
    employee, admin, url = thread
    client.post(url, headers=admin, json={"message": "Check the firewall", "is_internal": True})
    client.post(url, headers=admin, json={"message": "We are looking into it"})

    seen_by_staff = [m["message"] for m in client.get(url, headers=admin).json()]
    seen_by_employee = [m["message"] for m in client.get(url, headers=employee).json()]

    assert sorted(seen_by_staff) == ["Check the firewall", "We are looking into it"]
    assert seen_by_employee == ["We are looking into it"]


def test_employee_cannot_write_internal_note(client, thread):
    employee, _, url = thread

    response = client.post(url, headers=employee, json={"message": "x", "is_internal": True})

    assert response.status_code == 403
