from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.tickets.schemas import (
    CommentCreate,
    CommentResponse,
    TicketAssign,
    TicketCreate,
    TicketPriority,
    TicketResponse,
    TicketStatus,
    TicketStatusUpdate,
)
from app.modules.tickets.service import TicketService
from app.modules.users.schemas import UserResponse
from app.modules.users.service import get_current_user, require_role

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    data: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(require_role("client")),
):
    service = TicketService(db)
    return await service.create_ticket(data, author_id=current_user.id)

@router.get("", response_model=list[TicketResponse])
async def list_tickets(
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(get_current_user),
):
    service = TicketService(db)
    return await service.list_tickets(status_filter, priority, skip, limit)

@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(get_current_user),
):
    service = TicketService(db)
    return await service.get_ticket(ticket_id)

@router.patch("/{ticket_id}/assign", response_model=TicketResponse)
async def assign_ticket(
    ticket_id: int,
    data: TicketAssign,
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(require_role("agent", "admin")),
):
    service = TicketService(db)
    return await service.assign_agent(ticket_id, data.assignee_id)

@router.patch("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(require_role("agent", "admin")),
):
    service = TicketService(db)
    return await service.change_status(ticket_id, data.status)

@router.post("/{ticket_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    ticket_id: int,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user),
):
    service = TicketService(db)
    return await service.add_comment(ticket_id, current_user.id, data)

@router.get("/{ticket_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(get_current_user),
):
    service = TicketService(db)
    return await service.get_comments(ticket_id)
