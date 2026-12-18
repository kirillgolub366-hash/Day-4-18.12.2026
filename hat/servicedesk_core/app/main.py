from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.modules.notifications.router import router as notifications_router
from app.modules.notifications.service import register_notification_handlers
from app.modules.sla.router import router as sla_router
from app.modules.sla.service import register_sla_handlers
from app.modules.tickets.router import router as tickets_router
from app.modules.users.router import router as users_router

from app.modules.users import models as user_models  # noqa: F401
from app.modules.tickets import models as ticket_models  # noqa: F401
from app.modules.sla import models as sla_models  # noqa: F401
from app.modules.notifications import models as notification_models  # noqa: F401

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    register_sla_handlers()
    register_notification_handlers()
    yield

app = FastAPI(
    title="ServiceDesk Core API",
    description="Модульный монолит для управления заявками, SLA и уведомлениями",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(sla_router)
app.include_router(notifications_router)
