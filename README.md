# Telegram QR Attendance (Phase 2 Scaffold)

Python-first scaffold for the Telegram group attendance project.

## Stack

- Python 3.12+
- aiogram (Telegram bot)
- FastAPI (API endpoints)
- PostgreSQL + SQLAlchemy
- openpyxl (`.xlsx` export)

## Quick Start

1. Create and activate virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy environment file:
   - `copy .env.example .env` (Windows)
4. Fill `.env` values (especially `BOT_TOKEN`, `BOT_USERNAME`, and `DATABASE_URL`).
5. Run database migrations:
   - `alembic upgrade head`
6. Run API:
   - `uvicorn app.main:app --reload`
7. Run bot (separate terminal):
   - `python -m app.bot.runner`

## Database Migrations

- Create new revision:
  - `alembic revision -m "your change message"`
- Upgrade to latest:
  - `alembic upgrade head`
- Rollback one step:
  - `alembic downgrade -1`

Notes:
- `AUTO_CREATE_SCHEMA=false` by default so Alembic is the source of truth.
- Set `AUTO_CREATE_SCHEMA=true` only for quick local experiments.

## Production Operations

- Liveness endpoint: `GET /health`
- Readiness endpoint: `GET /health/ready`
- Launch and incident procedures:
- `docs/Phase-6-Production-Launch.md`
- `docs/Production-Runbook.md`

## Local Setup Guide

- Telegram + PostgreSQL setup:
- `docs/Setup-Telegram-and-DB.md`

## Implemented in this scaffold

- `/start_session [60|75]` command in Telegram group
- `/set_class_location <lat> <lng> [radius_m]` group command
- `/set_late_window <minutes>` group command
- `/pilot_report [days]` group command for pilot KPIs
- Group admin authorization checks for `/start_session` and `/set_*` commands
- QR deep link generation for check-in
- First-time student registration (full name only)
- Simple check-in mode: registered student scans QR (or taps Open Attendance) then taps Share Location once
- Bot marks present only if student location is inside class radius
- Default timing policy: `present` for first 5 minutes, then `late` for 15 minutes, then `rejected`
- Attendance status logic (`present`, `late`, `rejected`)
- `.xlsx` export command (`/export_last_session`)
- Background session status refresh job
- Auto group summary + auto `.xlsx` delivery when session closes
- Delivery retry with exponential backoff for failed report sends
- Teacher alert message after repeated report delivery failures
- Pilot analytics endpoint: `GET /pilot/classes/{group_id}/metrics?days=14`

Timing behavior:
- Default session timeline is 20 minutes total.
- First 5 minutes: `present`.
- Next 15 minutes: `late`.
- After 20 minutes: `rejected`.
- At session close, bot auto-posts summary and `.xlsx` export.

## Notes

- This is a Phase 2 foundation scaffold, not full production hardening.
- Runtime verification in a real Telegram test group is still required.
