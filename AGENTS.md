# Repository Guidelines

This repository contains a production‑ready Django 5 webapp with a Dutch UI for a cattery. It uses Django + allauth, Tailwind CSS via npm, SQLite (dev) and PostgreSQL (prod), Gunicorn, and Nginx.

## Project Structure & Module Organization
- `config/` — Django project (settings, `urls.py`, `wsgi.py`, `asgi.py`)
- `cattery/` — Main app (models, views, forms, admin, templates, static)
- `templates/` — Base templates and allauth overrides (NL)
- `static/`, `media/` — Collected assets at runtime
- Root: `manage.py`, `requirements.txt`, `package.json`, `postcss.config.js`, `tailwind.config.js`, `.env.example`, `README.md`
- Tests: `cattery/tests/` with files named `test_*.py`

## Build, Test, and Development Commands
- Install Python deps: `pip install -r requirements.txt`
- Install Node deps: `npm install`
- Tailwind dev build (watch): `npm run dev`
- Tailwind prod build: `npm run build`
- Migrate DB: `python manage.py migrate`
- Run locally: `python manage.py runserver`
- Run tests: `python manage.py test`
- Collect static (prod): `python manage.py collectstatic`
- Prod WSGI (example): `gunicorn config.wsgi:application`

## Coding Style & Naming Conventions
- Python: PEP 8, 4‑space indents; `snake_case` for variables/functions, `CamelCase` for classes.
- Imports: stdlib → third‑party → local, with blank lines between groups.
- Templates: Dutch labels/messages; Tailwind utility classes; keep components small and reusable.
- Static assets: put design files under `cattery/static/images/design/` and reference via `{% static %}`.

## Testing Guidelines
- Use Django’s test runner. Place tests in `cattery/tests/` named `test_*.py`.
- Prefer model/business logic tests; keep view tests template‑agnostic.
- Cover key validations (NL postcode/telefoon/foto) and permissions (login + e‑mail verificatie).
- Run: `python manage.py test`.

## Commit & Pull Request Guidelines
- Commits: concise, imperative subject with scope. Example: `cattery: add CatAssignment and admin action`.
- PRs: include a summary, linked issues, steps to test, and screenshots for UI changes.
- Keep changes focused; update docs and `.env.example` when adding settings.

## Security & Configuration Tips
- Use environment variables via `.env` (see `.env.example`). Never commit secrets.
- CSRF enabled by default; require login and verified e‑mail for subscriptions.
- Prod: PostgreSQL + Gunicorn behind Nginx; run `collectstatic` before deploy.

## Agent‑Specific Instructions
- Respect structure and naming; place new features in `cattery/` and add URLs in `config/urls.py`.
- When adding models, create migrations and register in admin (with list filters/search).
- Keep Dutch copy consistent; do not introduce unrelated changes.
