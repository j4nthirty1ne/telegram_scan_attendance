from contextlib import asynccontextmanager

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI

from app.api.routes import router as api_router
from app.config import get_settings
from app.db.init_db import init_db
from app.db.session import AsyncSessionLocal
from app.services.attendance import close_expired_sessions
from app.services.reporting import deliver_closed_session_reports


settings = get_settings()
scheduler = AsyncIOScheduler()
bot = Bot(token=settings.bot_token) if settings.bot_token else None


async def close_sessions_job() -> None:
    async with AsyncSessionLocal() as db:
        await close_expired_sessions(db)
        if bot is not None:
            await deliver_closed_session_reports(db, bot)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    scheduler.add_job(close_sessions_job, "interval", seconds=30, id="close-expired-sessions")
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)
    if bot is not None:
        await bot.session.close()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(api_router)
