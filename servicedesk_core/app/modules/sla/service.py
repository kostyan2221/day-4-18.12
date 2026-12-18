from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import SLABreachedEvent, TicketCreatedEvent, event_bus

from .models import SLARecord
from .repository import SLARepository

DEADLINES = {
    "high": timedelta(hours=2),
    "medium": timedelta(hours=8),
    "low": timedelta(hours=24),
}

class SLAService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = SLARepository(db)

    async def handle_ticket_created(self, event: TicketCreatedEvent) -> None:
        delta = DEADLINES.get(event.priority, DEADLINES["medium"])
        record = SLARecord(
            ticket_id=event.ticket_id,
            deadline_at=datetime.utcnow() + delta,
            is_breached=False,
        )
        await self.repo.create(record)

    async def check_breaches(self) -> list[SLARecord]:
        now = datetime.utcnow()
        records = await self.repo.list_all()
        breached: list[SLARecord] = []
        for record in records:
            if not record.is_breached and record.deadline_at < now:
                record.is_breached = True
                await self.repo.save(record)
                breached.append(record)
                await event_bus.publish(
                    SLABreachedEvent(ticket_id=record.ticket_id, recipient_id=0)
                )
        return breached

    async def get_by_ticket(self, ticket_id: int) -> SLARecord | None:
        return await self.repo.get_by_ticket(ticket_id)
