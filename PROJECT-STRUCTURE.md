# FactoryOS — Project Structure

FactoryOS is an **Enterprise Multi-Tenant Factory Management Platform** built with a **Django (Python) backend** and a **Next.js (React/TypeScript) frontend**.

---

## Top-Level Layout

```
factoryos_v2/                    # Project root
├── backend/                     # Django API server (Python)
│   ├── apps/                    #   49 Django apps (modules)
│   ├── config/                  #   Django settings, URLs, WSGI/ASGI
│   ├── requirements/            #   Python dependency files
│   ├── scripts/                 #   Utility & dev scripts
│   ├── manage.py                #   Django CLI entry point
│   ├── pyproject.toml           #   Python project config
│   ├── Dockerfile               #   Backend container image
│   └── Makefile                 #   Common backend commands
├── frontend/                    # Next.js web app (React/TypeScript)
│   ├── src/
│   │   ├── app/                 #   Next.js App Router pages (37 routes)
│   │   ├── components/          #   Reusable React components
│   │   ├── lib/                 #   API client, utils, auth helpers
│   │   └── stores/              #   Zustand state stores
│   ├── public/                  #   Static assets
│   ├── package.json             #   Node dependencies
│   └── Dockerfile               #   Frontend container image
├── docker-compose.yml           # Multi-service orchestration
├── nginx.conf                   # Reverse proxy config
├── .env / .env.example          # Environment variables
└── PROJECT-STRUCTURE.md         # This file
```

---

## Backend (`backend/`)

The backend is a **Django 4+** application with Django REST Framework (DRF), serving a RESTful JSON API. It runs under **Gunicorn** (production) or the Django dev server.

### How Django finds itself

`manage.py` is inside `backend/`. All Python imports use `backend/` as the root:
- `config.settings.dev` → `backend/config/settings/`
- `apps.accounts.models` → `backend/apps/accounts/`

### `backend/config/` — Django Configuration

| File | Purpose |
|------|---------|
| `settings/base.py` | Shared settings (DB, auth, REST, Celery, CORS, etc.) |
| `settings/dev.py` | Development overrides |
| `settings/production.py` | Production overrides |
| `urls.py` | Root URL routing — maps `/api/` to all Django apps |
| `wsgi.py` | WSGI entry point for Gunicorn |
| `asgi.py` | ASGI entry point (for WebSockets) |
| `celery.py` | Celery task queue configuration |

### `backend/apps/` — 49 Django Apps (Modules)

The apps are organized by **feature/phases**:

#### Phase 1 — Core Platform (16 apps)
| App | What it does |
|-----|-------------|
| `core` | Shared utilities, base models, permissions, pagination |
| `tenants` | Multi-tenant organization management |
| `accounts` | User accounts, authentication, JWT |
| `roles` | Role-based access control (RBAC) |
| `organization` | Company/organization structure |
| `licensing` | License management & enforcement |
| `api_gateway` | API key management, throttling |
| `connections` | Third-party integrations |
| `security` | Security settings, MFA, login policies |
| `audit` | Audit trail logging |
| `errors` | Error tracking & management |
| `monitoring` | System monitoring & health checks |
| `notifications` | In-app & email notification system |
| `support` | Support ticket system |
| `scheduler` | Scheduled tasks & cron jobs |
| `backup` | Database backup management |
| `dashboard` | Dashboard widgets & layouts |

#### Phase 2 — Industrial Data Platform (8 apps)
| App | What it does |
|-----|-------------|
| `plcs` | PLC (Programmable Logic Controller) integration |
| `forms` | Dynamic form builder |
| `warehouse` | Warehouse & inventory tracking |
| `analysis` | Data analysis & pivot tables |
| `charts` | Chart configuration & rendering |
| `formulas` | Custom formula engine |
| `dashboards` | Industrial dashboards |
| `reports` | Report generation & export |

#### Phase 3 — Alarms & Incidents (5 apps)
| App | What it does |
|-----|-------------|
| `alarms` | Real-time alarm management |
| `incidents` | Incident tracking & response |
| `workflows` | Workflow automation engine |
| `notify` | Real-time alerts (SMS, push) |
| `capa` | Corrective & Preventive Actions |

#### Phase 4 — Manufacturing Execution (MES, 8 apps)
| App | What it does |
|-----|-------------|
| `factory` | Factory/site management |
| `personnel` | Personnel & labor tracking |
| `shift` | Shift scheduling & handover |
| `production` | Production orders & tracking |
| `manufacturing` | Manufacturing execution |
| `kpi_engine` | KPI calculation engine |
| `attendance` | Attendance & time tracking |
| `tasks` | General task management |

#### Phase 5 — AI Analytics (7 apps)
| App | What it does |
|-----|-------------|
| `ai_providers` | AI provider integrations (LLMs) |
| `ai_analytics` | AI-powered data analysis |
| `ai_copilot` | AI assistant/copilot |
| `ai_predictions` | Predictive analytics |
| `ai_rca` | Root Cause Analysis with AI |
| `export_center` | Centralized data export |
| `report_engine` | Automated report generation |
| `share_center` | Report & dashboard sharing |

### `backend/requirements/` — Python Dependencies

| File | Used for |
|------|---------|
| `base.txt` | Shared packages (Django, DRF, Celery, Redis) |
| `dev.txt` | Development tools (pytest, coverage, debug) |
| `production.txt` | Production packages (Gunicorn, etc.) |

### `backend/scripts/` — Utility Scripts

| Directory | Contents |
|-----------|----------|
| `scripts/` | Deployment, setup, health-check, seed scripts |
| `scripts/gen/` | Code-generation scripts (`gen_*.py`, `fix_*.py`) and architecture docs |

---

## Frontend (`frontend/`)

The frontend is a **Next.js 14** application using the **App Router**, written in TypeScript.

### `frontend/src/app/` — Pages (Route Groups)

Each folder is a route:

| Route Group | Pages |
|-------------|-------|
| `(public)/` | Public routes |
| `admin/` | Admin panel |
| `dashboard/` | Main dashboard |
| `login/` | Login page |
| `factories/` | Factory management |
| `monitoring/` | Monitoring views |
| `audit/` | Audit log viewer |
| `backup/` | Backup management |
| `connections/` | Integration connections |
| `security/` | Security settings |
| `settings/` | User settings |
| `profile/` | User profile |
| `roles/` | Role management |
| `permissions/` | Permission management |
| `scheduler/` | Scheduled tasks |
| `notifications/` | Notification center |
| `support/` | Support tickets |
| `licenses/` | License management |
| `errors/` | Error tracking |
| `api-manager/` | API key management |
| `developer/` | Developer tools |
| `help/` | Help & docs |
| `logs/` | System logs |
| `release-notes/` | Changelogs |
| `init-auth/` | Auth initialization |
| `mfa-page.tsx` | Multi-factor auth |
| `login-page.tsx` | Login component |
| `factory-select-page.tsx` | Factory selector |
| `portal-select-page.tsx` | Portal selector |

### `frontend/src/components/` — Shared Components

| Group | What's inside |
|-------|-------------|
| `ui/` | Base UI components (buttons, inputs, modals) |
| `layout/` | Layout components (sidebar, header, theme) |
| `auth/` | Auth-related components |
| `ai/` | AI copilot components |

### `frontend/src/lib/` — Shared Utilities

| File | Purpose |
|------|---------|
| `api.ts` | Axios HTTP client setup |
| `constants.ts` | App-wide constants |
| `navigation.ts` | Sidebar & route navigation config |
| `permission-engine.ts` | Client-side permission checking |
| `utils.ts` | General utility functions |
| `dev-auth.ts` | Development-only auth helpers |

### `frontend/src/stores/` — Zustand State Stores

| Store | What it manages |
|-------|----------------|
| `auth-store.ts` | Auth state, tokens, user info |
| `theme-store.ts` | Light/dark theme |
| `navigation-store.ts` | Sidebar state |
| `notification-store.ts` | Real-time notifications |
| `workspace-store.ts` | Current workspace context |
| `portal-store.ts` | Portal selection |
| `license-store.ts` | License info |
| `feature-flags.ts` | Feature flag toggles |

---

## Infrastructure (`docker-compose.yml`)

The system runs as **6 Docker containers**:

| Service | Role |
|---------|------|
| **nginx** | Reverse proxy — routes `/api/` → backend, `/` → frontend, serves static/media files |
| **api** | Django Gunicorn server, serves REST API on port 8000 |
| **frontend** | Next.js standalone server on port 3000 |
| **worker** | Celery worker — processes background tasks |
| **beat** | Celery beat — scheduled task scheduler |
| **db** | PostgreSQL 16 database |
| **redis** | Redis 7 — message broker + cache |

### Request Flow

```
                         nginx (port 9090)
                        /                  \
              /api/*  /                      \  /*
              v                                v
        Django API (port 8000)          Next.js (port 3000)
              |                                |
        PostgreSQL + Redis            (serves React pages)
```

---

## Key Technologies

### Backend
- **Python 3.11** — Language
- **Django 4+** — Web framework
- **Django REST Framework** — API framework
- **PostgreSQL 16** — Primary database
- **Redis 7** — Cache, session store, Celery broker
- **Celery** — Async task queue
- **SimpleJWT** — JWT authentication
- **django-allauth** — Social auth & registration
- **drf-spectacular** — OpenAPI/Swagger docs
- **django-filter** — Query filtering

### Frontend
- **Next.js 14** — React framework with App Router
- **TypeScript** — Language
- **Tailwind CSS** — Utility-first styling
- **Zustand** — State management
- **TanStack React Query** — Server state & caching
- **TanStack React Table** — Data tables
- **React Hook Form + Zod** — Form validation
- **Recharts** — Charting library
- **Framer Motion** — Animations
- **next-auth** — Client auth
- **lucide-react** — Icons

---

## How to Run

### Development (without Docker)

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate    # Windows
pip install -r requirements/dev.txt
python manage.py migrate --settings=config.settings.dev
python manage.py runserver 0.0.0.0:8000 --settings=config.settings.dev

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Production (Docker)

```bash
docker-compose build
docker-compose up -d
```

The app is then available at **http://localhost:9090**.

---

## Quick Reference

| You want to... | Go to |
|----------------|-------|
| Add a new feature (backend) | Create a new app in `backend/apps/` |
| Add a new page (frontend) | Create a folder in `frontend/src/app/` |
| Change database settings | `backend/config/settings/base.py` |
| Add a CSS style | `frontend/src/app/globals.css` |
| Change API routes | `backend/config/urls.py` |
| Add a new API endpoint | Edit the `urls.py` in the relevant `backend/apps/<app>/` |
| Run Django commands | `cd backend && python manage.py <command>` |
| Run tests | `cd backend && pytest` |
| Check API docs | `http://localhost:8000/api/docs/` (Swagger) |
