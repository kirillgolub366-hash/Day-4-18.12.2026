from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

TicketPriority = Literal["low", "medium", "high"]
TicketStatus = Literal["new", "in_progress", "resolved", "closed"]

class TicketCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    priority: TicketPriority = "medium"

class TicketAssign(BaseModel):
    assignee_id: int

class TicketStatusUpdate(BaseModel):
    status: TicketStatus

class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: TicketPriority
    status: TicketStatus
    author_id: int
    assignee_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1)

class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    text: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
