# DevPulse — Backend

Developer activity & analytics dashboard. Built with Django, DRF, PostgreSQL, Celery + Redis.

## Stack

| Layer | Tech |
|---|---|
| API | Django 5 + Django REST Framework |
| Auth | GitHub OAuth 2.0 + JWT (SimpleJWT) |
| DB | PostgreSQL 16 |
| Cache / Broker | Redis 7 |
| Async tasks | Celery + django-celery-beat |
| CI data | GitHub Actions (webhooks + polling), Jenkins (REST polling) |
| Tests | pytest + factory-boy |

## Quick start

```bash
# 1. Clone and set up env
cp .env.example .env
# fill in GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET, etc.

# 2. Start services
docker compose up db redis -d

# 3. Install dependencies
make install

# 4. Run migrations
make migrate

# 5. Create superuser
python manage.py createsuperuser

# 6. Start dev server + worker (two terminals)
make run
make celery
```

Or run everything at once:
```bash
make docker-up
```

## Project structure

```
devpulse/
├── config/                  # Django settings, URLs, Celery, WSGI/ASGI
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   ├── local.py         # Dev overrides
│   │   ├── test.py          # Test overrides
│   │   └── production.py    # Prod (Sentry, S3, HSTS)
│   ├── api_router.py        # v1 URL aggregator
│   └── celery.py            # Celery app instance
│
├── apps/
│   ├── users/               # Custom User, Org, Membership + auth views
│   ├── integrations/        # Repo, Commit, PR, CIRun models + GitHub/Jenkins clients
│   ├── analytics/           # Aggregation queries + metric snapshot models
│   └── notifications/       # In-app notifications
│
├── core/                    # Shared base models, pagination, permissions, exceptions
├── tests/                   # pytest tests + factories
├── docker/                  # Dockerfile
├── .github/workflows/       # CI
└── Makefile
```

## API endpoints (v1)

| Method | Path | Description |
|---|---|---|
| POST | `/auth/token/` | Obtain JWT |
| POST | `/auth/token/refresh/` | Refresh JWT |
| GET | `/users/me/` | Current user profile |
| GET | `/users/orgs/` | My organizations |
| GET | `/integrations/repositories/` | List repos |
| POST | `/integrations/repositories/<id>/sync/` | Trigger sync |
| GET | `/integrations/repositories/<id>/commits/` | Commits |
| GET | `/integrations/repositories/<id>/pull-requests/` | PRs |
| GET | `/integrations/repositories/<id>/ci-runs/` | CI runs |
| POST | `/integrations/webhooks/github/` | GitHub webhook receiver |
| GET | `/analytics/commits/` | Commit activity (by date range) |
| GET | `/analytics/pull-requests/` | PR throughput |
| GET | `/analytics/ci/` | CI success rate |
| GET | `/analytics/leaderboard/` | Top contributors |
| GET | `/notifications/` | In-app notifications |

## Running tests

```bash
make test
# or with coverage report:
pytest --cov=apps --cov-report=html
```
