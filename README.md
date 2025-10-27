# Magic Meow (Django 5, NL)

Een productieklare Django 5 webapplicatie voor Magic Meow met Nederlandse UI. Authenticatie via e-mail (django-allauth), PostgreSQL (prod), SQLite (dev), Tailwind CSS voor styling, en deployment met Gunicorn + Nginx.

## Projectstructuur
- `config/`: settings, urls, wsgi, asgi
- `cattery/` (interne app): models, views, forms, admin, templates, static
- `magicmeow/`: alias-namespace voor URLs (gebruik `include('magicmeow.urls')`)
- `templates/`: basis templates + allauth-overrides (NL)
- Root: `manage.py`, `requirements.txt`, `package.json`, `postcss.config.js`, `tailwind.config.js`, `.env.example`

## Installatie (ontwikkelomgeving)
1. Python-omgeving:
   - `python -m venv .venv && source .venv/bin/activate`
   - `pip install -r requirements.txt`
2. Node/Tailwind:
   - `npm install`
   - Dev build (watch): `npm run dev`
   - Productie build: `npm run build`
3. Configuratie:
   - Kopieer `.env.example` naar `.env` en vul waarden in (SECRET_KEY, SMTP, etc.)
4. Database en gebruikers:
   - `python manage.py migrate`
   - `python manage.py createsuperuser`
5. Statics:
   - `python manage.py collectstatic` (voor productie)
6. Starten:
   - `python manage.py runserver`

## Authenticatie & e-mail
- Inloggen/registreren via `django-allauth` (e-mail + verplicht e-mailverificatie).
- SMTP uit `.env` (DEFAULT_FROM_EMAIL, EMAIL_HOST, ...).

## Beheer (admin)
- Django admin: `/admin/`
- Overzicht inschrijvingen per kat: `/admin/kat/<id>/inschrijvingen/`
- Admin-actie “Wijs kat toe…”: selecteer een inschrijver, maakt `CatAssignment`, zet status op Gereserveerd en verstuurt e-mail.

## Tailwind & assets
- Broncss: `cattery/static/src/tailwind.css` → output: `cattery/static/css/tailwind.css`.
- Plaats design assets in `static/images/design/` en verwijs ernaar in templates. Exporteer GIMP/XCF-lagen (bijv. `hero.jpg`) naar deze map.

## Productie
- Database: PostgreSQL via `DATABASE_URL` (bv. `postgres://user:pass@host:5432/db`).
- WSGI: `gunicorn config.wsgi:application` (systemd-service aan te raden).
- Nginx: serveert `/static/` en `/media/`, proxy naar Gunicorn (`/`). Vergeet `collectstatic` niet.

## Testen
- `python manage.py test`
