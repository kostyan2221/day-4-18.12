import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import SLABreachedEvent, TicketStatusChangedEvent

from .models import NotificationLog
from .repository import NotificationRepository

logger = logging.getLogger("notifications")

class NotificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = NotificationRepository(db)

    async def handle_status_changed(self, event: TicketStatusChangedEvent) -> None:
        message = f"Заявка #{event.ticket_id}: статус {event.old_status} → {event.new_status}"
        logger.info(message)
        await self.repo.create(NotificationLog(
            recipient_id=event.recipient_id,
            message=message,
            channel="console",
        ))

    async def handle_sla_breached(self, event: SLABreachedEvent) -> None:
        message = f"Заявка #{event.ticket_id}: нарушен срок SLA"
        logger.info(message)
        await self.repo.create(NotificationLog(
            recipient_id=event.recipient_id,
            message=message,
            channel="console",
        ))

    async def list_all(self) -> list[NotificationLog]:
        return await self.repo.list_all()
