import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.bot.handlers import router
from app.config import get_settings
from app.db.init_db import init_db
from app.db.session import AsyncSessionLocal
from app.services.attendance import close_expired_sessions
from app.services.reporting import deliver_closed_session_reports


settings = get_settings()
scheduler = AsyncIOScheduler()


async def main() -> None:
    if not settings.bot_token:
        raise RuntimeError("Missing BOT_TOKEN in environment.")

    await init_db()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher()
    dispatcher.include_router(router)

    async def close_sessions_job() -> None:
        async with AsyncSessionLocal() as db:
            await close_expired_sessions(db)
            await deliver_closed_session_reports(db, bot)

    scheduler.add_job(close_sessions_job, "interval", seconds=1200, id="bot-close-and-report")
    scheduler.start()
    try:
        await dispatcher.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
