import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import AsyncSessionLocal, init_db
from app.core.errors import register_error_handlers
from app.core.events import (
    SLABreachedEvent,
    TicketCreatedEvent,
    TicketStatusChangedEvent,
    event_bus,
)
from app.modules.notifications.router import router as notifications_router
from app.modules.notifications.service import NotificationService
from app.modules.sla.router import router as sla_router
from app.modules.sla.service import SLAService
from app.modules.tickets.router import router as tickets_router
from app.modules.users.router import router as users_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    async def on_ticket_created(event: TicketCreatedEvent):
        async with AsyncSessionLocal() as db:
            await SLAService(db).handle_ticket_created(event)

    async def on_status_changed(event: TicketStatusChangedEvent):
        async with AsyncSessionLocal() as db:
            await NotificationService(db).handle_status_changed(event)

    async def on_sla_breached(event: SLABreachedEvent):
        async with AsyncSessionLocal() as db:
            await NotificationService(db).handle_sla_breached(event)

    event_bus.subscribe(TicketCreatedEvent, on_ticket_created)
    event_bus.subscribe(TicketStatusChangedEvent, on_status_changed)
    event_bus.subscribe(SLABreachedEvent, on_sla_breached)

    yield

app = FastAPI(title="ServiceDesk Core", version="1.0.0", lifespan=lifespan)
register_error_handlers(app)

app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(sla_router)
app.include_router(notifications_router)

@app.get("/")
async def root():
    return {"service": "ServiceDesk Core", "status": "ok"}
