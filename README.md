# Drinks REST API

A Django REST Framework implementation of the original prototype's drinks catalog and webhook receiver. Each account has its own categories, drinks, and event receipts. Clients authenticate with JWT access/refresh tokens. Requests to the legacy `GET /drinks` and `POST /whurl[/]` routes also require authentication; unrestricted echo/debug logging has been removed.

## Local quick start

Python 3.10+. The local default uses SQLite and executes the receipt-processing task inline. This mode demonstrates the full API; it is not a background queue or a PostgreSQL performance test.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
# Generate a local signing secret without displaying it (do not overwrite an existing .env file).
( set -C; umask 077; python -c 'import secrets; print("DJANGO_SECRET_KEY="+secrets.token_urlsafe(48))' > .env )
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Request `POST /api/token/` with the local account's `username` and `password` to obtain an access and refresh token. Never put tokens in URLs. Send `Authorization: Bearer <access token>` on subsequent requests. `POST /api/token/refresh/` exchanges the refresh token for a new access token. Model access is scoped to the signed-in owner, including for staff; accounts are provisioned separately.

| Method | Route | Body / purpose |
|---|---|---|
| GET | / | Public health |
| POST | /api/categories/ | `{"name":"Tea"}` |
| POST | /api/drinks/ | `{"name":"Chai","category":1,"description":"Spiced tea"}` (use the returned category ID) |
| GET | /api/categories/, /api/drinks/, /api/events/ | 20-item pages with count, next, previous, results |
| GET, PATCH, DELETE | /api/drinks/{id}/, /api/categories/{id}/ | Owner-only detail and edits; reassign drinks before deleting their category |
| POST | /api/events/ | `{"payload":{"type":"received"}}`; stores a receipt and schedules processing |
| GET | /api/events/{id}/ | Owner-only state and timestamps |

Receipt processing is idempotent and local to the database; the service never executes or forwards arbitrary payloads. If publishing to Redis fails after storage, the service returns 503 with the stored receipt ID. Do not blindly resubmit a duplicate. After the broker recovers, an operator can dispatch `catalog.tasks.process_event.delay(event_id)` for a pending receipt.

## PostgreSQL + Redis worker

With Docker Compose, set a strong deployment-specific `POSTGRES_PASSWORD` alongside `DJANGO_SECRET_KEY` in the private `.env`. Run `docker compose up --build` and in another terminal run `docker compose exec web python manage.py createsuperuser`. The included example binds the web port to loopback only; database and broker have no published host ports. Migrations run before Gunicorn and Celery. This is a local deployment template, not a public-production hardening or operations claim. Use a trusted HTTPS ingress, approved secrets, backups, abuse controls and tested operations before any real deployment.

## Verification

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test catalog
```

Tests cover real token issue/refresh, cross-account isolation, category constraints, CRUD, paginated lists, and event state/replay/queue-failure behavior. Local SQLite/eager tests do not prove PostgreSQL, Docker or a real broker is deployed.

### Candidate acceptance

This candidate was exercised with a fresh disposable PostgreSQL 16.2 database, Redis 6.2.14, a separate Celery worker and Gunicorn on loopback: issued JWTs for a synthetic user, created a category/drink through HTTP, read the paginated result, submitted an event, and polled until the worker marked it processed. The five SQLite/eager tests also passed. Docker Compose itself, public ingress, production deployment and recovery under load were not tested.
