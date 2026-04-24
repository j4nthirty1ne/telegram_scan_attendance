from app.db.base import Base
from app.config import get_settings
from app.db.session import engine

# Import models so SQLAlchemy metadata is populated before create_all.
from app.db import models  # noqa: F401

settings = get_settings()


async def init_db() -> None:
    if not settings.auto_create_schema:
        return
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
