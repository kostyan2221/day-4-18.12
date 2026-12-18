from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.users.router import get_current_user, require_role

from .schemas import CommentCreate, CommentRead, TicketCreate, TicketRead, TicketUpdate
from .service import TicketService

router = APIRouter(prefix="/api/tickets", tags=["tickets"])

@router.post("", response_model=TicketRead, status_code=201)
async def create_ticket(
    data: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role("client", "admin")),
):
    return await TicketService(db).create(current_user.id, data)

@router.get("", response_model=list[TicketRead])
async def list_tickets(
    status_filter: str | None = Query(None, alias="status"),
    priority: str | None = None,
    offset: int = 0,
    limit: int = Query(20, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await TicketService(db).list(status_filter, priority, offset, limit)

@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await TicketService(db).get(ticket_id)

@router.put("/{ticket_id}", response_model=TicketRead)
async def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role("agent", "admin")),
):
    return await TicketService(db).update(ticket_id, data)

@router.post("/{ticket_id}/comments", response_model=CommentRead, status_code=201)
async def add_comment(
    ticket_id: int,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await TicketService(db).add_comment(ticket_id, current_user.id, data)

@router.get("/{ticket_id}/comments", response_model=list[CommentRead])
async def list_comments(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await TicketService(db).list_comments(ticket_id)
