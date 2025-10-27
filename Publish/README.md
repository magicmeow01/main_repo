Production deployment guide for magic-meow.nl (Ubuntu, terminal only)

Overview
- Stack: Django 5 + allauth, Gunicorn, Nginx, SQLite (prod), Tailwind CSS.
- This guide sets up a secure production instance at magic-meow.nl.
- All referenced config files are in this Publish/ folder.

Prerequisites
- Ubuntu 22.04 LTS or newer with sudo access.
- DNS A/AAAA records for magic-meow.nl (and optionally www.magic-meow.nl) pointing to your server IP.
- Open ports: 80/tcp and 443/tcp.

One-time server setup
1) Update and install system packages
   sudo apt update && sudo apt -y upgrade
   sudo apt -y install python3 python3-venv python3-pip build-essential git nginx curl

2) Install Node.js (for Tailwind build)
   # Recommended: Node 20.x via NodeSource
   curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
   sudo apt -y install nodejs

3) Create a deploy user and app directory
   sudo adduser --disabled-password --gecos "" magicmeow
   sudo mkdir -p /srv/magic-meow
   sudo chown -R magicmeow:magicmeow /srv/magic-meow

4) Copy project to the server (choose one)
   - Git clone:
     sudo -u magicmeow git clone <your-repo-url> /srv/magic-meow
   - Or rsync your local folder:
     rsync -avz --exclude .venv ./ /srv/magic-meow/

5) Create Python virtualenv and install dependencies
   cd /srv/magic-meow
   sudo -u magicmeow python3 -m venv .venv
   sudo -u magicmeow .venv/bin/pip install --upgrade pip
   sudo -u magicmeow .venv/bin/pip install -r requirements.txt

6) Build frontend CSS (Tailwind)
   cd /srv/magic-meow
   sudo -u magicmeow npm ci
   sudo -u magicmeow npm run build

Database (SQLite)
1) Create .env
   cp /srv/magic-meow/Publish/.env.production.example /srv/magic-meow/.env
   # Edit values inside to match your secrets and domain:
   nano /srv/magic-meow/.env

2) Initialize Django
   cd /srv/magic-meow
   sudo -u magicmeow .venv/bin/python manage.py migrate
   sudo -u magicmeow .venv/bin/python manage.py collectstatic --no-input
   sudo -u magicmeow .venv/bin/python manage.py createsuperuser

3) Set Sites framework domain (needed for emails and absolute URLs)
   sudo -u magicmeow .venv/bin/python manage.py shell -c "from django.contrib.sites.models import Site; s=Site.objects.get(pk=1); s.domain='magic-meow.nl'; s.name='Magic Meow'; s.save()"

Gunicorn as a systemd service
1) Install service unit
   sudo cp /srv/magic-meow/Publish/gunicorn-magic-meow.service /etc/systemd/system/gunicorn-magic-meow.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now gunicorn-magic-meow
   sudo systemctl status gunicorn-magic-meow --no-pager

Nginx
1) Install site config
   sudo cp /srv/magic-meow/Publish/nginx_magic-meow.nl.conf /etc/nginx/sites-available/magic-meow.nl
   # Update all absolute paths in the file if you changed /srv/magic-meow
   sudo ln -s /etc/nginx/sites-available/magic-meow.nl /etc/nginx/sites-enabled/magic-meow.nl || true
   sudo nginx -t
   sudo systemctl restart nginx

TLS/HTTPS (Let’s Encrypt)
1) Install certbot and request a certificate
   sudo apt -y install certbot python3-certbot-nginx
   sudo certbot --nginx -d magic-meow.nl -d www.magic-meow.nl
   # Follow prompts; choose redirect to enforce HTTPS
   sudo systemctl reload nginx

Verify
- App: curl -I https://magic-meow.nl/
- Admin: visit https://magic-meow.nl/admin/ and log in with the superuser.
- Configure under Geavanceerde instellingen:
  - Ontwerp-instellingen: fine-tune design/hero video.
  - Site-instellingen: maintenance mode, etc.
  - Geavanceerde instellingen: email, reCAPTCHA, Google, brute force.

Day-2 operations
Deploy updates
   # Option A: use the helper script (edit paths inside first)
   sudo bash /srv/magic-meow/Publish/deploy.sh

   # Option B: manual steps
   cd /srv/magic-meow
   sudo -u magicmeow git pull --rebase
   sudo -u magicmeow .venv/bin/pip install -r requirements.txt
   sudo -u magicmeow npm ci && sudo -u magicmeow npm run build
   sudo -u magicmeow .venv/bin/python manage.py migrate
   sudo -u magicmeow .venv/bin/python manage.py collectstatic --no-input
   sudo systemctl restart gunicorn-magic-meow

Logs and troubleshooting
- Gunicorn: sudo journalctl -u gunicorn-magic-meow -n 200 -f
- Nginx:    sudo tail -n 200 -f /var/log/nginx/access.log /var/log/nginx/error.log
- Django:   look for server.log files in project root if enabled, and settings.DEBUG must be False in prod

Security hardening (recommended)
- Set DEBUG=False in .env; restrict ALLOWED_HOSTS to magic-meow.nl,www.magic-meow.nl.
- Configure strong email credentials and reCAPTCHA keys in admin → Geavanceerde instellingen.
- Keep system packages updated (unattended-upgrades).
- Limit public SSH and use UFW: sudo ufw allow OpenSSH && sudo ufw allow 'Nginx Full' && sudo ufw enable

Notes on SQLite in production
- SQLite is simple and reliable for low to moderate traffic. It serializes writes,
  so heavy concurrent write load may be a bottleneck. You can migrate later to
  PostgreSQL by setting DATABASE_URL to a postgres:// URI and installing
  PostgreSQL; the rest of the stack remains unchanged.
