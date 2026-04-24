# Setup Telegram Bot and Database

Created: April 25, 2026

## 1. Telegram Bot Setup

1. Open Telegram and message `@BotFather`.
2. Run `/newbot`.
3. Set bot name and username (username must end with `bot`).
4. Copy the `BOT_TOKEN`.
5. Run `/setjoingroups` and enable joining groups for this bot.
6. Add bot to your class Telegram group.
7. Promote bot to group admin (recommended for stable group command access).
8. Get your bot username (without `@`) for `BOT_USERNAME`.

## 2. Environment Setup

1. Copy env template:
   - Windows PowerShell: `Copy-Item .env.example .env`
2. Edit `.env` with your Telegram values:
   - `BOT_TOKEN=<your token>`
   - `BOT_USERNAME=<your_bot_username_without_@>`
3. Keep DB URL as default if using Docker below:
   - `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/attendance`

## 3. Start PostgreSQL (Docker)

1. Make sure Docker Desktop is running.
2. Start database:
   - `docker compose up -d`
3. Check container:
   - `docker ps`

## 4. Install Python Dependencies

1. Create venv:
   - `python -m venv .venv`
2. Activate venv:
   - `.venv\Scripts\Activate.ps1`
3. Install packages:
   - `pip install -r requirements.txt`

## 5. Run Migrations

1. Apply schema:
   - `alembic upgrade head`

## 6. Start API and Bot

1. Terminal 1 (API):
   - `uvicorn app.main:app --reload`
2. Terminal 2 (Bot):
   - `python -m app.bot.runner`

## 7. Quick Verification

1. Open API health:
   - `http://127.0.0.1:8000/health`
   - `http://127.0.0.1:8000/health/ready`
2. In Telegram group:
   - Run `/start_session`
3. Scan QR using student account and complete DM flow.
