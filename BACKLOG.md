# Gen-M Backlog

Status values: 'TODO' | 'IN PROGRESS' | 'DONE'

| ID | Title | Status | Depends on |
|---|---|---|---|
| GEN-1 | Project scaffolding (corporate folder structure) | DONE | — |
| GEN-2 | Requirements & database design docs | DONE | GEN-1 |
| GEN-3 | Core app skeleton (FastAPI app, config, DB session) | DONE | GEN-2 |
| GEN-4 | User & Role models + Alembic migration | DONE | GEN-3 |
| GEN-5 | Auth service (password hashing, JWT) | DONE | GEN-4 |
| GEN-6 | Ticket model + CRUD endpoints | DONE | GEN-4 |
| GEN-7 | Tests for auth + tickets | DONE | GEN-5, GEN-6 |
| GEN-8 | Department & user admin endpoints | DONE | GEN-5 |
| GEN-9 | CI pipeline (GitHub Actions: lint, type-check, tests) | DONE | GEN-7 |
| GEN-10 | Asset CRUD endpoints | DONE | GEN-4 |
| GEN-11 | Frontend design doc (screens, API mapping, build order) | DONE | GEN-10 |
| GEN-12 | Login page | DONE | GEN-11 |
| GEN-13 | Ticket queue page | DONE | GEN-12 |
| GEN-14 | Ticket detail page + message thread | DONE | GEN-13 |
| GEN-15 | Dashboard with needs-attention list | DONE | GEN-14 |
| GEN-16 | Fix timestamp timezone bug (resolved_at vs created_at) | DONE | GEN-14 |
| GEN-17 | Return display names in ticket/message API responses | DONE | GEN-14 |
| GEN-18 | New-ticket form | DONE | GEN-13 |
| GEN-19 | Fix frontend timestamp display across timezones | DONE | GEN-16 |
| GEN-20 | Linux portability | DONE | GEN-19 |
| GEN-21 | Nginx + systemd deployment config and guide | DONE | GEN-20 |
| GEN-22 | Docs cleanup (backlog sync) | DONE | GEN-21 |
| GEN-23 | HTTPS on Nginx (self-signed) | DONE | GEN-21 |
| GEN-24 | Replace passlib with bcrypt (crypt deprecation) | DONE | GEN-23 |
| GEN-25 | Replace python-jose with PyJWT (utcnow deprecation) | DONE | GEN-24 |
| GEN-26 | Login rate limiting (DB-backed, 5 failures / 15 min) | DONE | GEN-25 |
| GEN-27 | Asset list page (read-only) | DONE | GEN-10 |
| GEN-28 | New-asset form | DONE | GEN-27 |
| GEN-29 | Edit asset | DONE | GEN-28 |
| GEN-30 | Database backup and restore scripts | DONE | GEN-29 |
| GEN-31 | User management page (admin: list and add users) | DONE | GEN-29 |
| GEN-32 | Departments page (admin: list and add departments) | DONE | GEN-31 |
| GEN-33 | Server-side validation for users and departments | DONE | GEN-32 |
| GEN-34 | Show validation errors clearly in forms | DONE | GEN-33 |
| GEN-35 | Edit and deactivate users | DONE | GEN-34 |
| GEN-36 | Block deactivated users at login | DONE | GEN-35 |
| GEN-37 | Ticket search and filters | DONE | GEN-36 |
| GEN-38 | Edit departments | DONE | GEN-37 |
| GEN-39 | Change my password | DONE | GEN-38 |
| GEN-40 | Sign out other sessions on password change | DONE | GEN-39 |
| GEN-41 | Recruiter-friendly README | DONE | GEN-40 |
| GEN-42 | Screenshots with demo data | DONE | GEN-41 |
| GEN-43 | Assign tickets to any agent | DONE | GEN-42 |
| GEN-44 | Internal notes on tickets | DONE | GEN-43 |

## Ticket format
Each ticket, when picked up, should have:
- **Description** — what needs to be built
- **Acceptance criteria** — how we know it's done
- **Branch** — `feature/GEN-<n>-<short-slug>`
