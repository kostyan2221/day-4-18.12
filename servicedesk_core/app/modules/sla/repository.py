from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import SLARecord

class SLARepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, record: SLARecord) -> SLARecord:
        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_by_ticket(self, ticket_id: int) -> SLARecord | None:
        result = await self.db.execute(select(SLARecord).where(SLARecord.ticket_id == ticket_id))
        return result.scalar_one_or_none()

    async def list_all(self) -> list[SLARecord]:
        result = await self.db.execute(select(SLARecord).order_by(SLARecord.id))
        return list(result.scalars().all())

    async def save(self, record: SLARecord) -> SLARecord:
        await self.db.commit()
        await self.db.refresh(record)
        return record

