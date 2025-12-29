# Auth & Event Platform (FastAPI + PostgreSQL)

A production-style backend project featuring:
- **Secure authentication** (JWT access tokens + rotating refresh tokens)
- **Role-based access control (RBAC)** with an **admin** role
- A lightweight **event-driven message bus** (publish/consume/ack) with visibility timeouts
- A minimal **web UI** for manual testing (register/login/events)
- A simple **worker** script that consumes events and acks them

This repo is designed as a **CV-grade backend system** that demonstrates real-world patterns used in scalable services.

---

## Features

### Authentication
- Register users with email + password
- Password hashing using **bcrypt**
- JWT **access token** (short-lived)
- **Refresh token rotation** (refresh issues a new refresh token; old refresh becomes invalid)
- Logout revokes refresh token
- Clean error handling:
  - `409` email already exists
  - `401` invalid credentials
  - `422` invalid input

### Admin (RBAC)
- `admin`-only endpoints to:
  - list users
  - create users
  - change user role (`user` / `admin`)
  - enable/disable users

> First admin is bootstrapped via DB update (secure pattern).

### Event Bus (Event-driven)
- `POST /events/publish` - publish event to a topic
- `POST /events/consume` - consumer pulls events (locks them with visibility timeout)
- `POST /events/ack` - acknowledge processed events
- Supports:
  - **idempotency key** (avoid duplicates)
  - **visibility timeouts** (re-deliver if worker crashes)
  - attempt counters (foundation for dead-letter behavior)

### Web UI
- Available at `/`
- Lets you register/login and test events quickly

### Worker
- `worker.py` consumes events (ex: `auth.user_registered`)
- simulates processing (prints payload)
- acks events for reliability

---

## Tech Stack
- **Python 3.11+**
- **FastAPI**
- **SQLModel / SQLAlchemy**
- **PostgreSQL** (Docker)
- **Uvicorn**
- **Pydantic v2**
- Minimal frontend: HTML/CSS/JS

---

## Project Structure (high level)


app/
auth/ # hashing, JWT helpers, auth dependencies
models/ # SQLModel tables (User, RefreshToken, Event, etc.)
routes/ # API routers (auth, events, admin, web)
schemas/ # Pydantic request/response models
services/ # business logic (auth_service, event_service)
web/ # index.html UI served from FastAPI
worker.py # event consumer example
docker-compose.yml # postgres setup
.env.example # environment template (create your own .env)


---

## Setup & Run

### 1) Create `.env`
Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg2://auth:auth@localhost:5432/authdb
JWT_SECRET=change_me_dev_secret
REFRESH_TOKEN_HMAC_SECRET=change_me_refresh_secret


docker compose up -d


python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt


uvicorn app.main:app --reload

Web UI: http://127.0.0.1:8000/
Swagger docs: http://127.0.0.1:8000/docs

docker ps

#In case you want to add an admin
docker exec -it auth_service-db-1 psql -U auth -d authdb

UPDATE users SET role='admin' WHERE email='your_email@example.com';
SELECT email, role FROM users;
\q

python worker.py

$env:ACCESS_TOKEN="PASTE_ACCESS_TOKEN"

python worker.py

API Quick Examples
Register

POST /auth/register

{"email":"user@example.com","password":"Password123!"}

Login

POST /auth/login

{"email":"user@example.com","password":"Password123!"}

Publish Event

POST /events/publish (requires Authorization Bearer token)

{
  "topic":"auth.user_registered",
  "payload":{"email":"user@example.com"},
  "idempotency_key":"reg-1"
}

Consume + Ack

POST /events/consume

{"topic":"auth.user_registered","consumer":"worker-1","max_messages":5,"visibility_timeout_seconds":30}


POST /events/ack

{"consumer":"worker-1","event_ids":["<uuid>"]}


