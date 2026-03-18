#!/usr/bin/env bash
set -euo pipefail

echo "==> DevPulse dev setup"

# 1. Virtual env
if [ ! -d ".venv" ]; then
  python3.12 -m venv .venv
  echo "Created .venv"
fi
source .venv/bin/activate

# 2. Dependencies
pip install -q -r requirements/dev.txt
echo "Dependencies installed"

# 3. Env file
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Copied .env.example -> .env (fill in GitHub OAuth credentials)"
fi

# 4. Start docker services
docker compose up db redis -d
echo "Waiting for Postgres..."
sleep 3

# 5. Migrations
python manage.py migrate --noinput
echo "Migrations applied"

# 6. Superuser (non-interactive with env vars)
DJANGO_SUPERUSER_USERNAME=admin \
DJANGO_SUPERUSER_EMAIL=admin@devpulse.local \
DJANGO_SUPERUSER_PASSWORD=admin \
python manage.py createsuperuser --noinput 2>/dev/null || true

echo ""
echo "==> Setup complete."
echo "    Run: make run        (API server on :8000)"
echo "    Run: make celery     (Celery worker)"
echo "    Admin: http://localhost:8000/admin  (admin / admin)"
