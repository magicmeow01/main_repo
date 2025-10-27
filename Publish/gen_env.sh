#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-/srv/magic-meow/.env}"

echo "This script will generate a production .env for Magic Meow."
echo "It runs locally on your server; secrets are not sent anywhere."
echo

read -r -p "Domain (default: magic-meow.nl): " DOMAIN
DOMAIN=${DOMAIN:-magic-meow.nl}
read -r -p "Also allow www.${DOMAIN}? [Y/n]: " WITH_WWW
WITH_WWW=${WITH_WWW:-Y}

DEFAULT_FROM="no-reply@${DOMAIN}"
read -r -p "Default from email (default: ${DEFAULT_FROM}): " FROM_EMAIL
FROM_EMAIL=${FROM_EMAIL:-${DEFAULT_FROM}}

read -r -p "Use SQLite at /srv/magic-meow/db.sqlite3? [Y/n]: " USE_SQLITE
USE_SQLITE=${USE_SQLITE:-Y}
if [[ "${USE_SQLITE}" =~ ^[Yy]$ ]]; then
  DB_URL="sqlite:////srv/magic-meow/db.sqlite3"
else
  echo "Enter DATABASE_URL (e.g. postgres://user:pass@host:5432/dbname):"
  read -r DB_URL
fi

read -r -p "Configure SMTP now? [Y/n]: " SMTP_YN
SMTP_YN=${SMTP_YN:-Y}
SMTP_BLOCK="# Email (SMTP)\nEMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend\nDEFAULT_FROM_EMAIL=${FROM_EMAIL}\nEMAIL_HOST=\nEMAIL_PORT=587\nEMAIL_HOST_USER=\nEMAIL_HOST_PASSWORD=\nEMAIL_USE_TLS=True\nEMAIL_USE_SSL=False"
if [[ "${SMTP_YN}" =~ ^[Yy]$ ]]; then
  read -r -p "SMTP host (e.g. smtp.provider.tld): " SMTP_HOST
  read -r -p "SMTP port [587 for TLS, 465 for SSL] (default 587): " SMTP_PORT
  SMTP_PORT=${SMTP_PORT:-587}
  read -r -p "Use SSL (port 465)? [y/N]: " SMTP_SSL
  SMTP_SSL=${SMTP_SSL:-N}
  if [[ "${SMTP_SSL}" =~ ^[Yy]$ ]]; then
    USE_SSL=True; USE_TLS=False
  else
    USE_SSL=False; USE_TLS=True
  fi
  read -r -p "SMTP username: " SMTP_USER
  echo -n "SMTP password (input hidden): "
  stty -echo; read -r SMTP_PASSWORD; stty echo; echo
  SMTP_BLOCK="# Email (SMTP)\nEMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend\nDEFAULT_FROM_EMAIL=${FROM_EMAIL}\nEMAIL_HOST=${SMTP_HOST}\nEMAIL_PORT=${SMTP_PORT}\nEMAIL_HOST_USER=${SMTP_USER}\nEMAIL_HOST_PASSWORD=${SMTP_PASSWORD}\nEMAIL_USE_TLS=${USE_TLS}\nEMAIL_USE_SSL=${USE_SSL}"
fi

SECRET=$(python3 - <<'PY'
import secrets, string
alphabet = string.ascii_letters + string.digits + string.punctuation
# Remove quotes and backslashes to avoid .env parsing issues
alphabet = alphabet.replace('"','').replace("'",'').replace('\\','')
print(''.join(secrets.choice(alphabet) for _ in range(64)))
PY
)

if [[ "${WITH_WWW}" =~ ^[Yy]$ ]]; then
  HOSTS="${DOMAIN},www.${DOMAIN}"
else
  HOSTS="${DOMAIN}"
fi

cat > "${TARGET}" <<EOF
# Django
SECRET_KEY=${SECRET}
DEBUG=False
ALLOWED_HOSTS=${HOSTS}

# Database
DATABASE_URL=${DB_URL}

${SMTP_BLOCK}

# Optional Google OAuth
GOOGLE_ENABLED=False
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
EOF

chmod 600 "${TARGET}"
echo "Wrote ${TARGET}."
echo "Done."

