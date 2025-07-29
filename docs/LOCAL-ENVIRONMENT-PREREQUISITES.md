# Local environment prerequisites (Django admin & aspire-middleware)

To run the Django admin UI (and the full app) locally, install and run the following.

---

## 1. **Python**

| Requirement | Version / notes |
|-------------|------------------|
| **Python**  | **3.10** (matches Dockerfile) |

- Install from [python.org](https://www.python.org/downloads/) or your package manager.
- Ensure `python` and `pip` are on your PATH.

---

## 2. **Database: PostgreSQL**

| Requirement | Version / notes |
|-------------|------------------|
| **PostgreSQL** | **12** or compatible (project uses `postgres:12.0-alpine` in Docker) |

- **Option A (recommended):** Run via Docker (no local PostgreSQL install):
  ```powershell
  docker-compose up -d db
  ```
  Uses image `postgres:12.0-alpine`. Port **5432** must be free.

- **Option B:** Install PostgreSQL 12+ on Windows and create:
  - Database name: `aspire`
  - User: `aspire`
  - Password: `aspire`
  - Port: `5432`

- **Connection:** Set in `.env`: `DATABASE_HOST=127.0.0.1` (or `db` if app runs inside Docker).

---

## 3. **Redis**

| Requirement | Version / notes |
|-------------|------------------|
| **Redis**   | Any recent stable (project uses `redis:alpine` in Docker) |

Used for:

- **Django cache** (`django_redis`)
- **Celery** broker (if you run Celery workers)

- **Option A (recommended):** Run via Docker:
  ```powershell
  docker-compose up -d redis
  ```
  With the updated `docker-compose.yml`, Redis is exposed on port **6379**.

- **Option B:** Install Redis on Windows (e.g. WSL or a Windows port) and ensure it listens on **6379**.

- **Connection:** Set in `.env`: `REDIS_HOST=127.0.0.1` (or `redis` if app runs inside Docker).

---

## 4. **Environment variables (.env)**

Copy `.env.local.example` to `.env` and set at least:

| Variable | Purpose | Example (local) |
|----------|---------|------------------|
| `DATABASE_NAME` | PostgreSQL database name | `aspire` |
| `DATABASE_USER` | PostgreSQL user | `aspire` |
| `DATABASE_PASSWORD` | PostgreSQL password | `aspire` |
| `DATABASE_HOST` | DB host (use `127.0.0.1` when running app on host) | `127.0.0.1` |
| `DATABASE_PORT` | PostgreSQL port | `5432` |
| `ENGINE` | Django DB backend | `django.db.backends.postgresql_psycopg2` |
| `REDIS_HOST` | Redis host (use `127.0.0.1` when running app on host) | `127.0.0.1` |
| `REDIS_PORT` | Redis port | `6379` |
| `DJANGO_SUPERUSER_USERNAME` | Admin login | `admin` |
| `DJANGO_SUPERUSER_EMAIL` | Admin email | `admin@mail.com` |
| `DJANGO_SUPERUSER_PASSWORD` | Admin password | `password` |

Optional for local dev: `INFISICAL_*` (only needed if you use Infisical in Docker/entrypoint).

---

## 5. **Docker (optional but recommended)**

| Requirement | Purpose |
|-------------|--------|
| **Docker Desktop** (or Docker Engine + Compose) | Run **PostgreSQL** and **Redis** without installing them on Windows |

- Download: [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/).
- After install, from the project root:
  ```powershell
  docker-compose up -d db redis
  ```
- If you prefer not to use Docker, you must install and run PostgreSQL and Redis yourself (see above).

---

## 6. **Python dependencies**

From the project root:

```powershell
cd aspire-middleware
pip install -r requirements.txt
```

Important stacks used:

- **Django 4.2** + **django-unfold** (admin UI)
- **PostgreSQL driver:** `psycopg2-binary`
- **Redis:** `django-redis`, `redis`
- **ASGI server:** `uvicorn`
- **FastAPI** (app is Django + FastAPI)

---

## 7. **Summary checklist**

| # | Item | Required for admin UI? |
|---|------|------------------------|
| 1 | **Python 3.10** | Yes |
| 2 | **PostgreSQL** (local or Docker) | Yes |
| 3 | **Redis** (local or Docker) | Yes (cache + Celery config) |
| 4 | **`.env`** (from `.env.local.example`) | Yes |
| 5 | **Docker** (for DB + Redis only) | No, but recommended |
| 6 | **`pip install -r requirements.txt`** | Yes |

---

## 8. **Quick start (with Docker for DB + Redis)**

1. Install **Python 3.10** and **Docker Desktop**.
2. Copy `.env.local.example` to `.env`; set `DATABASE_HOST=127.0.0.1` and `REDIS_HOST=127.0.0.1`.
3. Start DB and Redis: `docker-compose up -d db redis`.
4. Install deps: `pip install -r requirements.txt`.
5. Migrate: `python manage.py migrate`.
6. Create superuser: `python manage.py createsuperuser --no-input`.
7. Collect static: `python manage.py collectstatic --no-input`.
8. Run: `uvicorn website.asgi:app --reload --host 127.0.0.1 --port 8000`.
9. Open admin: **http://127.0.0.1:8000/django/admin/** (login: admin / password).

Or use the script: `.\run-admin-local.ps1`.

---

## 9. **Windows 10 native install (no Docker)**

Use this if you want everything installed directly on Windows 10 (no Docker).

### 9.1 Python 3.10

1. Go to [python.org/downloads](https://www.python.org/downloads/) and download **Python 3.10** for Windows (64-bit recommended).
2. Run the installer.
3. **Important:** Check **“Add Python to PATH”**, then choose **“Install Now”** (or “Customize” and ensure “Add to PATH” is checked).
4. Open a **new** PowerShell window and verify:
   ```powershell
   python --version
   pip --version
   ```
   You should see `Python 3.10.x` and a pip version.

---

### 9.2 PostgreSQL 12+

1. Download the Windows installer from [postgresql.org/download/windows](https://www.postgresql.org/download/windows/) (e.g. **PostgreSQL 16** or **12**).
2. Run the installer. During setup:
   - Set a **password for the `postgres` superuser** (remember it).
   - Keep default port **5432** unless you need another.
   - Optionally install **Stack Builder** (not required for this project).
3. After install, **create the project database and user**:
   - Open **pgAdmin** (installed with PostgreSQL) or use **psql** from “SQL Shell (psql)” in the Start menu.
   - In psql, connect as `postgres` (it will ask for the password you set), then run:
     ```sql
     CREATE USER aspire WITH PASSWORD 'aspire';
     CREATE DATABASE aspire OWNER aspire;
     \q
     ```
   - Or in pgAdmin: create a new Login/Group Role `aspire` with password `aspire`, then create Database `aspire` with owner `aspire`.
4. Ensure the **PostgreSQL service** is running:
   - **Services** (Win + R → `services.msc`) → find **“postgresql-x64-16”** (or your version) → set Startup type **Automatic** and **Start** if needed.

---

### 9.3 Redis (Memurai on Windows)

Redis does not ship an official Windows build. The recommended native option on Windows is **Memurai** (Redis-compatible, runs as a normal Windows app/service).

1. Download **Memurai Developer Edition** (free for dev) from [memurai.com](https://www.memurai.com/) → Get Memurai / Download.
2. Run the **Memurai installer** (`.msi`).
   - Use default port **6379** (same as Redis).
   - Optionally install as a **Windows service** so it starts with Windows.
3. After install, Memurai runs like Redis on port **6379**. No config change is needed in your `.env` (`REDIS_HOST=127.0.0.1`, `REDIS_PORT=6379`).

**Alternative:** If you use **WSL2**, you can install Redis inside Ubuntu (`sudo apt install redis-server`) and connect from Windows with `REDIS_HOST=localhost` (WSL2 forwards localhost). Prefer Memurai if you want a purely Windows native setup.

---

### 9.4 Environment file (.env)

1. In the project folder `aspire-middleware`, copy the example env file:
   ```powershell
   cd c:\Users\a\aspire\aspire-middleware
   copy .env.local.example .env
   ```
2. Edit `.env` and set (for native install everything is on localhost):
   - `DATABASE_HOST=127.0.0.1`
   - `REDIS_HOST=127.0.0.1`
   - Keep `DATABASE_NAME=aspire`, `DATABASE_USER=aspire`, `DATABASE_PASSWORD=aspire`, `DATABASE_PORT=5432`, `ENGINE=django.db.backends.postgresql_psycopg2`.
   - Keep `REDIS_PORT=6379` and the `DJANGO_SUPERUSER_*` values (e.g. admin / password).

---

### 9.5 Python dependencies and running the app

In PowerShell, from the project folder:

```powershell
cd c:\Users\a\aspire\aspire-middleware
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser --no-input
python manage.py collectstatic --no-input
uvicorn website.asgi:app --reload --host 127.0.0.1 --port 8000
```

Then open: **http://127.0.0.1:8000/django/admin/** and log in with **admin** / **password**.

---

### 9.6 Windows native checklist

| Step | What to install / do |
|------|----------------------|
| 1 | **Python 3.10** from python.org, “Add to PATH” |
| 2 | **PostgreSQL 12+** from postgresql.org; create user `aspire` and database `aspire` |
| 3 | **Memurai** from memurai.com (Redis-compatible, port 6379) |
| 4 | Copy `.env.local.example` to `.env`; set `DATABASE_HOST=127.0.0.1`, `REDIS_HOST=127.0.0.1` |
| 5 | `pip install -r requirements.txt`; migrate; createsuperuser; collectstatic; run uvicorn |
