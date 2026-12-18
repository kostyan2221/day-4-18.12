from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import NotificationLog

class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, log: NotificationLog) -> NotificationLog:
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log

    async def list_all(self) -> list[NotificationLog]:
        result = await self.db.execute(select(NotificationLog).order_by(NotificationLog.id))
        return list(result.scalars().all())

