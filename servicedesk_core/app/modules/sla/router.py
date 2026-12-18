from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.users.router import require_role

from .schemas import SLARecordRead
from .service import SLAService

router = APIRouter(prefix="/api/sla", tags=["sla"])

@router.get("/{ticket_id}", response_model=SLARecordRead)
async def get_sla(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role("agent", "admin")),
):
    record = await SLAService(db).get_by_ticket(ticket_id)
    if not record:
        raise HTTPException(status_code=404, detail="SLA не найден")
    return record

@router.post("/check")
async def check_breaches(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    breached = await SLAService(db).check_breaches()
    return {"breached": [r.ticket_id for r in breached]}
