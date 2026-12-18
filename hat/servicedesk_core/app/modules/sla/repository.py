from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.sla.models import SLARecord

class SLARepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, ticket_id: int, deadline_at: datetime) -> SLARecord:
        record = SLARecord(ticket_id=ticket_id, deadline_at=deadline_at, is_breached=False)
        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_by_ticket_id(self, ticket_id: int) -> SLARecord | None:
        result = await self.db.execute(select(SLARecord).where(SLARecord.ticket_id == ticket_id))
        return result.scalar_one_or_none()

    async def get_active_records(self) -> list[SLARecord]:
        result = await self.db.execute(select(SLARecord).where(SLARecord.is_breached == False))
        return list(result.scalars().all())

    async def save(self, record: SLARecord) -> SLARecord:
        await self.db.commit()
        await self.db.refresh(record)
        return record
