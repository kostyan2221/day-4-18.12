from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

class SLARecord(Base):
    __tablename__ = "sla_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ticket_id: Mapped[int] = mapped_column(Integer, ForeignKey("tickets.id"), nullable=False, unique=True)
    deadline_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    is_breached: Mapped[bool] = mapped_column(Boolean, default=False)
