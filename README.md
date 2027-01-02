# Gen-M

A helpdesk web application for IT teams: support tickets, IT assets, users and
departments, with role-based access control.

Built with FastAPI, MySQL and plain HTML, CSS and JavaScript.

## Screenshots

| Sign in | Dashboard |
|---|---|
| ![Sign in](docs/screenshots/login.png) | ![Dashboard](docs/screenshots/dashboard.png) |

| Ticket queue | User management |
|---|---|
| ![Ticket queue](docs/screenshots/queue.png) | ![Users](docs/screenshots/users.png) |

## Features

- **Tickets:** raise requests, set priority, follow the conversation, and search
  or filter the queue by status and priority.
- **Internal notes:** staff can add ticket notes that employees never see.
- **Dashboard:** see the tickets that need attention and how many are urgent.
- **Assets:** register and update IT equipment and assign it to users.
- **Administration:** add, edit and deactivate users; manage departments.
- **Accounts:** users change their own password.

## Roles

| Role | Sees these tickets | Can also |
|---|---|---|
| Employee | Their own | Edit their ticket while it is open |
| IT agent | Assigned to them, plus unassigned ones in their department | Update tickets and assets |
| Manager | Their department's | Update tickets |
| Admin | All | Manage assets, users and departments |

## Security

- Passwords are hashed with bcrypt.
- Signed, expiring JWT access tokens.
- Failed sign-ins are rate limited per email and IP address.
- Changing or resetting a password signs out other sessions.
- Deactivated accounts cannot sign in.
- Input is validated on the server, and permissions are enforced by the API.

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic |
| Database | MySQL 8 |
| Frontend | HTML, CSS, JavaScript (no framework) |
| Quality | pytest, ruff, mypy, GitHub Actions |
| Deployment | Ubuntu, Nginx (HTTPS), systemd |
| Operations | PowerShell backup and restore-test scripts |

## Run it locally (Windows)

You need Python 3.12 and MySQL 8.

1. Create a MySQL database and a user with access to it.
2. In PowerShell:

```powershell
git clone https://github.com/Melvin1420/Gen-M.git
cd Gen-M
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # then edit .env
alembic upgrade head
python scripts\create_admin.py
uvicorn gen_m.main:app --app-dir src
```

3. Open http://127.0.0.1:8000. API documentation is at http://127.0.0.1:8000/docs.

## Tests

Create a separate `gen_m_test` database, give your MySQL user access, then run:

```powershell
pip install -r requirements-dev.txt
pytest
```

## More documentation

- [Architecture](docs/architecture.md)
- [Database design](docs/database-design.md)
- [Deployment on Ubuntu](docs/deployment.md)
- [Backup and restore](docs/backup-restore.md)
- [Backlog](BACKLOG.md)
