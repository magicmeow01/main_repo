#!/usr/bin/env bash
set -euo pipefail

# Configuration
APP_DIR="/srv/magic-meow"
USER="magicmeow"
SERVICE="gunicorn-magic-meow"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Please run as root (sudo)." >&2
  exit 1
fi

echo "[1/6] Pulling latest code..."
cd "$APP_DIR"
sudo -u "$USER" git pull --rebase || true

echo "[2/6] Installing Python deps..."
sudo -u "$USER" "$APP_DIR/.venv/bin/pip" install -r requirements.txt

echo "[3/6] Building Tailwind CSS..."
sudo -u "$USER" npm ci
sudo -u "$USER" npm run build

echo "[4/6] Applying migrations..."
sudo -u "$USER" "$APP_DIR/.venv/bin/python" manage.py migrate --noinput

echo "[5/6] Collecting static files..."
sudo -u "$USER" "$APP_DIR/.venv/bin/python" manage.py collectstatic --no-input

echo "[6/6] Restarting Gunicorn..."
systemctl restart "$SERVICE"
systemctl --no-pager --full status "$SERVICE" | sed -n '1,50p'
echo "Deploy completed."

