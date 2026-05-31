# Xtian Connect — Backend API

FastAPI + SQLite backend for the Xtian Connect WiFi captive-portal app. It provides
central accounts, packages, hotspots, payments (with a swappable provider), connection
sessions, and an admin API.

## Run locally (Windows / PowerShell)

```powershell
cd F:\xtian_connect_backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env        # then edit SECRET_KEY etc.
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8010
```

- API root: http://127.0.0.1:8010/
- **Interactive docs (try every endpoint): http://127.0.0.1:8010/docs**

On first run the database (`xtian.db`) is created and seeded with packages,
hotspots, and a default admin.

## Default admin (change after first login)

- **Phone:** `+255700000000`
- **PIN:** `482913`

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/register` | — | Create account → JWT |
| POST | `/auth/login` | — | Phone + PIN → JWT |
| GET | `/auth/me` | user | Current profile |
| GET | `/packages` | — | Active packages |
| GET | `/hotspots` | — | Hotspots + coverage radius |
| POST | `/payments/initiate` | user | Start a purchase (mobile money / card / voucher) |
| GET | `/payments/{reference}` | user | Poll payment status |
| POST | `/payments/webhook` | provider | Provider confirms payment |
| GET | `/sessions/current` | user | Active connection session |
| POST | `/sessions/usage` | user | Report data used (server enforces cap) |
| GET | `/transactions` | user | My purchases |
| GET | `/admin/stats` | admin | Users / sales / revenue / active sessions |
| GET | `/admin/users` | admin | All users |
| GET | `/admin/transactions` | admin | All transactions |
| GET | `/admin/packages` | admin | All packages (incl. inactive) |
| PATCH | `/admin/packages/{id}` | admin | Edit a package |
| PATCH | `/admin/hotspots/{id}` | admin | Set coverage radius |

## Payments: how it works / going live

`PAYMENT_PROVIDER=sandbox` mimics a real mobile-money STK push: `/payments/initiate`
returns immediately with a **pending** transaction, then the provider confirms a few
seconds later and the server activates the session — exactly the async flow real
providers use. The client polls `GET /payments/{reference}` until `success`/`failed`.

To go live with **Selcom / ZenoPay / M-Pesa Daraja**:
1. Add a provider class in `app/services/payment_provider.py` implementing `initiate()`
   (call the provider's API to trigger the STK push).
2. Point the provider's callback URL at `POST /payments/webhook` and verify its
   signature there before trusting the result.
3. Put your keys in `.env` and set `PAYMENT_PROVIDER=selcom` (or `zenopay`).

No other code changes are needed — sessions activate automatically on `success`.

## Enforcing real internet access

This API decides *who has paid*. To actually switch internet on/off you connect it to
a hotspot gateway (e.g. **MikroTik Hotspot + RADIUS**): on session activation, grant
the user's device/MAC; on expiry or data cap, revoke it.

## Deploy (Render — simplest)

1. Push this folder to a Git repo.
2. New Web Service on Render → build `pip install -r requirements.txt`,
   start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Set env vars from `.env.example` (use a strong `SECRET_KEY`).
   For more than light traffic, switch `DATABASE_URL` to a Postgres URL.
