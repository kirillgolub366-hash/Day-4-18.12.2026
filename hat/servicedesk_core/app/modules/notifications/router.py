from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.notifications.schemas import NotificationResponse
from app.modules.notifications.service import NotificationService
from app.modules.users.schemas import UserResponse
from app.modules.users.service import get_current_user

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])

@router.get("", response_model=list[NotificationResponse])
async def list_notifications(
    db: AsyncSession = Depends(get_db),
    _: UserResponse = Depends(get_current_user),
):
    service = NotificationService(db)
    return await service.get_logs()
