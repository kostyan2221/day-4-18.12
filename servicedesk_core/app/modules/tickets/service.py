from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import TicketCreatedEvent, TicketStatusChangedEvent, event_bus

from .models import Ticket, TicketComment
from .repository import TicketRepository
from .schemas import CommentCreate, TicketCreate, TicketUpdate

class TicketService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = TicketRepository(db)

    async def create(self, author_id: int, data: TicketCreate) -> Ticket:
        ticket = Ticket(
            title=data.title,
            description=data.description,
            priority=data.priority,
            author_id=author_id,
        )
        saved = await self.repo.create(ticket)
        await event_bus.publish(
            TicketCreatedEvent(ticket_id=saved.id, author_id=author_id, priority=saved.priority)
        )
        return saved

    async def get(self, ticket_id: int) -> Ticket:
        ticket = await self.repo.get(ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="Заявка не найдена")
        return ticket

    async def list(self, status: str | None, priority: str | None, offset: int, limit: int):
        return await self.repo.list_tickets(status, priority, offset, limit)

    async def update(self, ticket_id: int, data: TicketUpdate) -> Ticket:
        ticket = await self.get(ticket_id)
        old_status = ticket.status
        if data.status is not None:
            ticket.status = data.status
        if data.assignee_id is not None:
            ticket.assignee_id = data.assignee_id
        saved = await self.repo.save(ticket)
        if data.status is not None and data.status != old_status:
            await event_bus.publish(
                TicketStatusChangedEvent(
                    ticket_id=saved.id,
                    old_status=old_status,
                    new_status=saved.status,
                    recipient_id=saved.author_id,
                )
            )
        return saved

    async def add_comment(self, ticket_id: int, author_id: int, data: CommentCreate) -> TicketComment:
        await self.get(ticket_id)
        comment = TicketComment(ticket_id=ticket_id, author_id=author_id, text=data.text)
        return await self.repo.add_comment(comment)

    async def list_comments(self, ticket_id: int) -> list[TicketComment]:
        await self.get(ticket_id)
        return await self.repo.list_comments(ticket_id)


