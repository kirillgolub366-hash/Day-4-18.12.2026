from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.tickets.models import Ticket, TicketComment

class TicketRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, title: str, description: str, priority: str, author_id: int) -> Ticket:
        ticket = Ticket(
            title=title,
            description=description,
            priority=priority,
            status="new",
            author_id=author_id,
        )
        self.db.add(ticket)
        await self.db.commit()
        await self.db.refresh(ticket)
        return ticket

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        result = await self.db.execute(select(Ticket).where(Ticket.id == ticket_id))
        return result.scalar_one_or_none()

    async def list_tickets(
        self,
        status: str | None = None,
        priority: str | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Ticket]:
        stmt = select(Ticket)
        if status:
            stmt = stmt.where(Ticket.status == status)
        if priority:
            stmt = stmt.where(Ticket.priority == priority)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def save(self, ticket: Ticket) -> Ticket:
        await self.db.commit()
        await self.db.refresh(ticket)
        return ticket

    async def add_comment(self, ticket_id: int, author_id: int, text: str) -> TicketComment:
        comment = TicketComment(ticket_id=ticket_id, author_id=author_id, text=text)
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def get_comments(self, ticket_id: int) -> list[TicketComment]:
        result = await self.db.execute(
            select(TicketComment).where(TicketComment.ticket_id == ticket_id)
        )
        return list(result.scalars().all())
