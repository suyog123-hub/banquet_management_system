# Banquet Management System

A Django REST Framework backend for managing banquet/wedding hall bookings, blogs,
contact requests, and organization information.

## Features

- **Accounts** — custom user model, email OTP verification, JWT authentication
  (access/refresh tokens), login, logout, staff users, and temporary login lockouts.
- **Bookings** — banquet hall booking endpoints.
- **Blog** — blog post management.
- **Contact** — contact section with Swagger-documented views and custom responses.
- **Organization** — organization/core information management.
- **API docs** — Swagger UI (`/swagger/`), ReDoc (`/redoc/`), and raw schema
  (`/swagger.json`) via `drf-yasg`.
- **Infrastructure** — PostgreSQL + Redis via Docker Compose, Gunicorn, WhiteNoise,
  structured logging, caching, CORS, and pytest-based tests.

## Tech stack

- Python / Django 6
- Django REST Framework + SimpleJWT + drf-yasg
- PostgreSQL, Redis, Gunicorn, WhiteNoise
- pytest / pytest-django, factory-boy, coverage

## Getting started

### Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Fill in SECRET_KEY, email credentials, and allowed origins in .env

python manage.py migrate
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

### Docker Compose

```bash
docker compose up --build
```

This starts the web app on port `8000`, PostgreSQL on `5432`, and Redis on `6379`.

## Configuration

Environment variables are read from `.env` (see `.env.example`):

| Variable | Description |
| --- | --- |
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Debug mode flag |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | Credentials for sending OTP emails |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed frontend origins |
| `CORS_ALLOW_CREDENTIALS` | Allow credentials in cross-origin requests |

## Testing

```bash
pytest
```

## API documentation

Once the server is running:

- Swagger UI: `http://127.0.0.1:8000/swagger/`
- ReDoc: `http://127.0.0.1:8000/redoc/`
- Schema JSON: `http://127.0.0.1:8000/swagger.json`
