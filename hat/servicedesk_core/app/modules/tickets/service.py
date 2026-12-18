from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import TicketCreatedEvent, TicketStatusChangedEvent, event_bus
from app.modules.tickets.repository import TicketRepository
from app.modules.tickets.schemas import (
    CommentCreate,
    CommentResponse,
    TicketCreate,
    TicketResponse,
)
from app.modules.users.service import UserService

class TicketService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = TicketRepository(db)

    async def create_ticket(self, data: TicketCreate, author_id: int) -> TicketResponse:
        ticket = await self.repo.create(
            title=data.title,
            description=data.description,
            priority=data.priority,
            author_id=author_id,
        )
        await event_bus.publish(
            TicketCreatedEvent(
                ticket_id=ticket.id,
                author_id=ticket.author_id,
                priority=ticket.priority,
            )
        )
        return TicketResponse.model_validate(ticket)

    async def get_ticket(self, ticket_id: int) -> TicketResponse:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Заявка с id={ticket_id} не найдена",
            )
        return TicketResponse.model_validate(ticket)

    async def list_tickets(
        self,
        status_filter: str | None = None,
        priority_filter: str | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[TicketResponse]:
        tickets = await self.repo.list_tickets(status_filter, priority_filter, skip, limit)
        return [TicketResponse.model_validate(t) for t in tickets]

    async def assign_agent(self, ticket_id: int, assignee_id: int) -> TicketResponse:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заявка не найдена")

        user_service = UserService(self.db)
        assignee = await user_service.get_user_by_id(assignee_id)
        if assignee.role not in ("agent", "admin"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Исполнителем может быть только пользователь с ролью agent или admin",
            )

        ticket.assignee_id = assignee_id
        updated = await self.repo.save(ticket)
        return TicketResponse.model_validate(updated)

    async def change_status(self, ticket_id: int, new_status: str) -> TicketResponse:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заявка не найдена")

        old_status = ticket.status
        ticket.status = new_status
        updated = await self.repo.save(ticket)

        await event_bus.publish(
            TicketStatusChangedEvent(
                ticket_id=updated.id,
                author_id=updated.author_id,
                old_status=old_status,
                new_status=new_status,
            )
        )
        return TicketResponse.model_validate(updated)

    async def add_comment(
        self, ticket_id: int, author_id: int, data: CommentCreate
    ) -> CommentResponse:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заявка не найдена")

        comment = await self.repo.add_comment(ticket_id, author_id, data.text)
        return CommentResponse.model_validate(comment)

    async def get_comments(self, ticket_id: int) -> list[CommentResponse]:
        comments = await self.repo.get_comments(ticket_id)
        return [CommentResponse.model_validate(c) for c in comments]
