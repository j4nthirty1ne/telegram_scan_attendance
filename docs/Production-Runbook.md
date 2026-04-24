# Production Runbook - Telegram QR Attendance

Created: April 25, 2026

## 1. Required Services

- API service: FastAPI (`app.main:app`)
- Bot service: aiogram runner (`python -m app.bot.runner`)
- PostgreSQL database

## 2. Environment Setup

Required environment values:

- `DATABASE_URL`
- `BOT_TOKEN`
- `BOT_USERNAME`
- `JWT_SECRET`
- `APP_ENV=production`

Recommended values:

- `AUTO_CREATE_SCHEMA=false`
- `DEFAULT_SESSION_SECONDS=60`
- `OPTIONAL_SESSION_SECONDS=75`
- `DEFAULT_LATE_WINDOW_MINUTES=10`
- `DEFAULT_GEOFENCE_RADIUS_M=100`

## 3. Deployment Steps

1. Pull latest production release.
2. Install dependencies.
3. Run migrations:
- `alembic upgrade head`
4. Start API service:
- `uvicorn app.main:app --host 0.0.0.0 --port 8000`
5. Start bot service:
- `python -m app.bot.runner`

## 4. Smoke Test Checklist

1. API health check:
- `GET /health` returns `ok`
2. API readiness check:
- `GET /health/ready` returns `ready`
3. Telegram commands in class group:
- `/start_session`
- `/set_class_location`
- `/export_last_session`
4. Student private flow:
- QR scan
- registration/check-in
5. Session closure:
- auto summary in group
- auto `.xlsx` file posted

## 5. Monitoring Signals

- Error rate from API logs
- Failed report delivery attempts
- Report retry backlog (`report_next_retry_at` not null)
- Rejected attendance spike by class

## 6. Incident Response

Severity levels:

- P1: full attendance flow outage in live class
- P2: partial failure (export/reporting delay)
- P3: non-blocking UI/message issue

Immediate actions:

1. Confirm scope (single class or global).
2. Check API readiness endpoint.
3. Check bot token/service status.
4. Check DB connectivity and migration status.
5. Apply workaround (manual export or manual attendance) if needed.

## 7. Rollback Procedure

1. Stop current app services.
2. Deploy last known good release.
3. Restart API and bot.
4. Run smoke checks.
5. Announce service restoration.

## 8. Operational Ownership

- Product Owner: policy decisions and teacher communication
- Engineering Lead: production fixes and rollback decisions
- Operations/Admin: daily monitoring and issue triage
