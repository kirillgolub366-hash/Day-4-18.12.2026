from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.notifications.models import NotificationLog

class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self, recipient_id: int, message: str, channel: str = "console"
    ) -> NotificationLog:
        log = NotificationLog(recipient_id=recipient_id, message=message, channel=channel)
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log

    async def list_all(self) -> list[NotificationLog]:
        result = await self.db.execute(select(NotificationLog))
        return list(result.scalars().all())
