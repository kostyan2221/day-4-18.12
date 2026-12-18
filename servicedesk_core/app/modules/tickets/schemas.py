from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Priority = Literal["low", "medium", "high"]
Status = Literal["new", "in_progress", "resolved", "closed"]

class TicketCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    priority: Priority = "medium"

class TicketUpdate(BaseModel):
    status: Status | None = None
    assignee_id: int | None = None

class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    author_id: int
    assignee_id: int | None
    created_at: datetime

class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=2000)

class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    author_id: int
    text: str
    created_at: datetime
