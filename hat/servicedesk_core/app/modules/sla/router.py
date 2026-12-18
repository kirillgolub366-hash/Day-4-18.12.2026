from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.sla.schemas import SLAResponse
from app.modules.sla.service import SLAService
from app.modules.users.schemas import UserResponse
from app.modules.users.service import get_current_user, require_role

router = APIRouter(prefix="/api/sla", tags=["SLA"])

@router.get("/ticket/{ticket_id}", response_model=SLAResponse)
async def get_ticket_sla(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(get_current_user),
):
    service = SLAService(db)
    return await service.get_by_ticket(ticket_id)

@router.post("/check-breaches", response_model=list[SLAResponse])
async def check_breaches(
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(require_role("agent", "admin")),
):
    service = SLAService(db)
    return await service.check_breached_slas()
