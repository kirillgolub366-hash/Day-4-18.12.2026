import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.events import (
    SLABreachedEvent,
    TicketCreatedEvent,
    TicketStatusChangedEvent,
    event_bus,
)
from app.modules.notifications.repository import NotificationRepository
from app.modules.notifications.schemas import NotificationResponse

logger = logging.getLogger("servicedesk.notifications")
logging.basicConfig(level=logging.INFO)

class NotificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = NotificationRepository(db)

    async def send_notification(
        self, recipient_id: int, message: str, channel: str = "console"
    ) -> NotificationResponse:
        log = await self.repo.create(recipient_id=recipient_id, message=message, channel=channel)
        logger.info("[NOTIFICATION -> user:%s | %s] %s", recipient_id, channel, message)
        return NotificationResponse.model_validate(log)

    async def get_logs(self) -> list[NotificationResponse]:
        logs = await self.repo.list_all()
        return [NotificationResponse.model_validate(item) for item in logs]

async def on_ticket_created_notify(event: TicketCreatedEvent) -> None:
    async with AsyncSessionLocal() as db:
        service = NotificationService(db)
        await service.send_notification(
            recipient_id=event.author_id,
            message=f"Заявка #{event.ticket_id} создана (приоритет: {event.priority}).",
            channel="console",
        )

async def on_ticket_status_changed(event: TicketStatusChangedEvent) -> None:
    async with AsyncSessionLocal() as db:
        service = NotificationService(db)
        await service.send_notification(
            recipient_id=event.author_id,
            message=f"Статус заявки #{event.ticket_id} изменён с '{event.old_status}' на '{event.new_status}'.",
            channel="email",
        )

async def on_sla_breached(event: SLABreachedEvent) -> None:
    async with AsyncSessionLocal() as db:
        service = NotificationService(db)
        recipient = event.assignee_id or event.author_id
        await service.send_notification(
            recipient_id=recipient,
            message=f"ВНИМАНИЕ! Нарушен срок SLA по заявке #{event.ticket_id}.",
            channel="email",
        )

def register_notification_handlers() -> None:
    event_bus.subscribe(TicketCreatedEvent, on_ticket_created_notify)
    event_bus.subscribe(TicketStatusChangedEvent, on_ticket_status_changed)
    event_bus.subscribe(SLABreachedEvent, on_sla_breached)
