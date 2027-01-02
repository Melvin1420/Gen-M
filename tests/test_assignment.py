from __future__ import annotations

import pytest

from gen_m.models.department import Department
from gen_m.models.user import UserRole
from tests.utils import auth_headers


@pytest.fixture()
def setup(client, db_session, make_user):
    department = Department(name="Support")
    db_session.add(department)
    db_session.commit()

    def headers(email, role):
        user, password = make_user(email, role=role, department_id=department.id)
        return user, auth_headers(client, user.email, password)

    admin, admin_headers = headers("admin@example.com", UserRole.ADMIN)
    ticket = client.post(
        "/api/v1/tickets",
        headers=admin_headers,
        json={
            "title": "VPN down",
            "description": "Cannot connect",
            "category": "Network",
            "department_id": department.id,
        },
    ).json()
    return headers, admin_headers, f"/api/v1/tickets/{ticket['id']}"


def test_agents_list_has_only_active_staff(client, make_user, setup):
    headers, admin_headers, _ = setup
    headers("agent@example.com", UserRole.IT_AGENT)
    _, employee_headers = headers("worker@example.com", UserRole.EMPLOYEE)

    response = client.get("/api/v1/tickets/agents", headers=admin_headers)

    assert [agent["full_name"] for agent in response.json()] == ["admin", "agent"]
    assert client.get("/api/v1/tickets/agents", headers=employee_headers).status_code == 403


def test_assign_to_another_agent(client, setup):
    headers, admin_headers, url = setup
    agent, _ = headers("agent@example.com", UserRole.IT_AGENT)

    response = client.patch(url, headers=admin_headers, json={"assigned_agent_id": agent.id})

    assert response.status_code == 200
    assert response.json()["assigned_agent_name"] == "agent"


@pytest.mark.parametrize("role,active", [(UserRole.EMPLOYEE, True), (UserRole.IT_AGENT, False)])
def test_cannot_assign_to_ineligible_user(client, db_session, setup, role, active):
    headers, admin_headers, url = setup
    target, _ = headers("target@example.com", role)
    target.is_active = active
    db_session.commit()

    response = client.patch(url, headers=admin_headers, json={"assigned_agent_id": target.id})

    assert response.status_code == 400


def test_manager_cannot_assign(client, setup):
    headers, _, url = setup
    manager, manager_headers = headers("manager@example.com", UserRole.MANAGER)

    response = client.patch(url, headers=manager_headers, json={"assigned_agent_id": manager.id})

    assert response.status_code == 403
