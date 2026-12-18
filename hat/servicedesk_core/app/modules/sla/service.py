from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.events import SLABreachedEvent, TicketCreatedEvent, event_bus
from app.modules.sla.repository import SLARepository
from app.modules.sla.schemas import SLAResponse
from app.modules.tickets.service import TicketService

PRIORITY_HOURS = {
    "high": 2,
    "medium": 8,
    "low": 24,
}

class SLAService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = SLARepository(db)

    def calculate_deadline(self, priority: str, base_time: datetime | None = None) -> datetime:
        now = base_time or datetime.now(timezone.utc)
        hours = PRIORITY_HOURS.get(priority, 8)
        return now + timedelta(hours=hours)

    async def create_sla_for_ticket(self, ticket_id: int, priority: str) -> SLAResponse:
        deadline = self.calculate_deadline(priority)
        record = await self.repo.create(ticket_id=ticket_id, deadline_at=deadline)
        return SLAResponse.model_validate(record)

    async def get_by_ticket(self, ticket_id: int) -> SLAResponse:
        record = await self.repo.get_by_ticket_id(ticket_id)
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"SLA для заявки id={ticket_id} не найдена",
            )
        return SLAResponse.model_validate(record)

    async def check_breached_slas(self) -> list[SLAResponse]:
        now = datetime.now(timezone.utc)
        records = await self.repo.get_active_records()
        breached_list: list[SLAResponse] = []
        ticket_service = TicketService(self.db)

        for record in records:
            deadline = record.deadline_at
            if deadline.tzinfo is None:
                deadline = deadline.replace(tzinfo=timezone.utc)

            if deadline < now:
                ticket = await ticket_service.get_ticket(record.ticket_id)
                if ticket.status not in ("resolved", "closed"):
                    record.is_breached = True
                    updated = await self.repo.save(record)
                    breached_list.append(SLAResponse.model_validate(updated))
                    await event_bus.publish(
                        SLABreachedEvent(
                            ticket_id=ticket.id,
                            author_id=ticket.author_id,
                            assignee_id=ticket.assignee_id,
                        )
                    )
        return breached_list

async def on_ticket_created(event: TicketCreatedEvent) -> None:
    async with AsyncSessionLocal() as db:
        service = SLAService(db)
        await service.create_sla_for_ticket(event.ticket_id, event.priority)

def register_sla_handlers() -> None:
    event_bus.subscribe(TicketCreatedEvent, on_ticket_created)
