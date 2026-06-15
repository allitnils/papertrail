from collections.abc import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from api.db.session import get_db
from api.config import Settings, get_settings


async def db_session(session: AsyncSession = Depends(get_db)) -> AsyncGenerator[AsyncSession, None]:
    yield session


def settings_dep(settings: Settings = Depends(get_settings)) -> Settings:
    return settings
