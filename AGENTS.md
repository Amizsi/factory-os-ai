# AGENTS.md — FactoryOS

FactoryOS is a factory management platform: Django REST Framework backend (`backend/`) + Next.js frontend (`frontend/`), deployed with Docker Compose + nginx.

## Repository layout

- `backend/` — Django project. Apps live in `backend/apps/` (49 apps), settings in `backend/config/settings/`.
- `frontend/` — Next.js 14 app (TypeScript, Tailwind). API client in `frontend/src/lib/api.ts`.
- `docker-compose.yml`, `nginx.conf`, `backend/Dockerfile`, `frontend/Dockerfile` — deployment.
- `backend/requirements/` — `base.txt`, `dev.txt`, `production.txt`.

## Common commands

### Backend (run from `backend/`, with the project venv's python)

- Settings module: `manage.py` defaults to `config.settings.local`. Docker uses `config.settings.production`.
- `python manage.py runserver` — dev server
- `python manage.py makemigrations <app>` / `migrate`
- `python manage.py check` — system checks; also run `--settings=config.settings.dev` and `--settings=config.settings.production`
- `python manage.py test apps.<app>` — Django test runner; individual apps have `tests.py` (8 apps have them), no pytest config
- Scripts outside `manage.py` need `PYTHONPATH=backend` and `DJANGO_SETTINGS_MODULE=config.settings.local` (or `dev`) set.

### Frontend (run from `frontend/`)

- `npm install` then `npx next dev -p <port>` — dev server (note: `npm run dev -- --port` is the wrong syntax)
- `npm run build` — production build (also runs lint + type check); outputs `.next/standalone` (config `output: "standalone"`)

### Docker

- `docker compose up -d --build` — full stack (db, redis, migrate, api, worker, beat, frontend, nginx)
- A one-shot `migrate` service runs `migrate` + `collectstatic` before `api`/`worker`/`beat` start (`service_completed_successfully`).
- nginx is the only public entry point (port 9090). It proxies `/api/` and `/admin/` → `api:8000`, `/` → `frontend:3000`. Static/media come from named volumes mounted at `/static` / `/media`.

## Conventions & known facts

- **Throttle rates**: `apikey` must stay in `DEFAULT_THROTTLE_RATES` in `backend/config/settings/base.py` (it's `1000/hour`) — APIKeyRateThrottle is enabled by default, and a missing rate raises `KeyError` → 500 on every request.
- **Tenant middleware** (`backend/apps/core/middlewares/tenant.py`): invalid-UUID tenant lookups raise `ValidationError` (not `ValueError`) on Django 4.2+; the except clause must catch all three.
- **Pagination**: viewsets whose queryset lacks an explicit `order_by` trigger `UnorderedObjectListWarning` on paginated endpoints — keep explicit ordering on `queryset` and in `get_queryset` (see `backend/apps/accounts/views.py`).
- **Migration rule**: every app in `backend/apps/` with concrete models must have a `migrations/__init__.py` package. Django silently skips apps without one — `makemigrations` then never considers them.
- **Circular FK**: `accounts <-> roles` are mutually dependent by design; migrations are split so `roles` doesn't depend on `AUTH_USER_MODEL` (`roles/0001`), with the bridging `UserPermissionOverride` in `roles/0002`.
- `django_celery_beat` is a production-only app: it's in `requirements/production.txt` and must be appended to `INSTALLED_APPS` in `backend/config/settings/production.py` (NOT base.py — it isn't installed in dev environments).
- Production settings require the `SECRET_KEY` env var and filter empty entries from `ALLOWED_HOSTS` / `CORS_ALLOWED_ORIGINS` / `CSRF_TRUSTED_ORIGINS` (raw `''.split(',')` fails `4_0.E001` / `corsheaders.E013`).
- Frontend calls the API via relative `/api` (baseURL in `api.ts`). In dev, `next.config.js` rewrites `/api/*` to `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`). In Docker, nginx routes `/api/` directly to `api:8000`, and `NEXT_PUBLIC_API_URL` is injected as a build arg (inlined at build time) — keep build arg and runtime env in `docker-compose.yml` identical.
- Deployment notes: the frontend Dockerfile must run `npm ci` WITHOUT `--only=production` (the builder needs devDependencies: typescript, tailwind, postcss). nginx `alias` paths must match the compose volume mounts (`/static`, `/media` — not `/app/...`). `.env*.local` is excluded from the Docker build context via `frontend/.dockerignore`.

## Local DB

- Local dev database is SQLite at `backend/dev.sqlite3` (settings `local.py`). Stale/inconsistent copies are preserved as `*.bak` rather than deleted (reversible-cleanup policy).
- A dev superuser exists in the rebuilt DB: `admin@factory.local` / `Admin@12345` (for smoke-testing auth flows; do not treat as production credentials).

## Current status (as of the last audit)

- All 1434 registered routes pass an authenticated route sweep (only 200/401/403/404/405 statuses).
- `manage.py check` passes for dev, local, and production settings.
- Frontend `npm run build` passes (lint + type check + standalone output).
- docker-compose / nginx / Dockerfile mismatches found in review have been fixed (see files above).
