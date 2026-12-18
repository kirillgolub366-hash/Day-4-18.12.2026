from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.modules.notifications.service import NotificationService
from app.modules.sla.service import SLAService
from app.modules.tickets.schemas import TicketCreate
from app.modules.tickets.service import TicketService
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService

@pytest.mark.asyncio
async def test_user_registration_with_mock():
    mock_db = AsyncMock()
    service = UserService(mock_db)
    service.repo.get_by_email = AsyncMock(return_value=None)

    fake_user = MagicMock(
        id=1,
        email="client@example.com",
        full_name="Иван Иванов",
        role="client",
        is_active=True,
    )
    service.repo.create = AsyncMock(return_value=fake_user)

    result = await service.register_user(
        UserCreate(email="client@example.com", password="secret", full_name="Иван Иванов")
    )
    assert result.id == 1
    assert result.role == "client"

@pytest.mark.asyncio
async def test_ticket_creation_publishes_event():
    mock_db = AsyncMock()
    service = TicketService(mock_db)
    fake_ticket = MagicMock(
        id=10,
        title="Не работает принтер",
        description="Нужна помощь",
        priority="high",
        status="new",
        author_id=1,
        assignee_id=None,
        created_at=datetime.now(timezone.utc),
    )
    service.repo.create = AsyncMock(return_value=fake_ticket)

    with patch("app.modules.tickets.service.event_bus.publish", new_callable=AsyncMock) as mock_pub:
        ticket = await service.create_ticket(
            TicketCreate(title="Не работает принтер", description="Нужна помощь", priority="high"),
            author_id=1,
        )
        assert ticket.id == 10
        mock_pub.assert_awaited_once()

def test_sla_deadline_calculation():
    service = SLAService(AsyncMock())
    base = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
    assert service.calculate_deadline("high", base) == base + timedelta(hours=2)
    assert service.calculate_deadline("medium", base) == base + timedelta(hours=8)
    assert service.calculate_deadline("low", base) == base + timedelta(hours=24)

@pytest.mark.asyncio
async def test_notification_send_with_mock():
    mock_db = AsyncMock()
    service = NotificationService(mock_db)
    fake_log = MagicMock(
        id=1,
        recipient_id=1,
        message="Тестовое уведомление",
        channel="console",
        sent_at=datetime.now(timezone.utc),
    )
    service.repo.create = AsyncMock(return_value=fake_log)

    res = await service.send_notification(1, "Тестовое уведомление", "console")
    assert res.recipient_id == 1
    assert res.message == "Тестовое уведомление"
