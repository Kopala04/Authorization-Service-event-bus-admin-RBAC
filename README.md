# Auth Service (FastAPI)

Production-style authentication service with:
- JWT access tokens (short-lived)
- Refresh tokens (stored hashed) + rotation
- Refresh token revocation (logout)
- Audit events (login success/failure, refresh, logout)
- Alembic migrations
- Pytest coverage

## Token model
- Access token: JWT (expires in 15 min)
- Refresh token: random secret (expires in 14 days)
- Refresh tokens are stored hashed using HMAC-SHA256 (never stored raw)
- Refresh endpoint rotates tokens: old refresh is revoked, new one issued
- Reusing an old refresh token fails (prevents replay)

## Run locally (Postgres)
1) Copy env:
```bash
cp .env.example .env
