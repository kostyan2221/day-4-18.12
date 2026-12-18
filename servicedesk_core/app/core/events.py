from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Coroutine

@dataclass
class DomainEvent:
    occurred_at: datetime = field(default_factory=datetime.utcnow)

@dataclass
class TicketCreatedEvent(DomainEvent):
    ticket_id: int = 0
    author_id: int = 0
    priority: str = "medium"

@dataclass
class TicketStatusChangedEvent(DomainEvent):
    ticket_id: int = 0
    old_status: str = ""
    new_status: str = ""
    recipient_id: int = 0

@dataclass
class SLABreachedEvent(DomainEvent):
    ticket_id: int = 0
    recipient_id: int = 0

Handler = Callable[[Any], Coroutine[Any, Any, None]]

class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[type, list[Handler]] = defaultdict(list)

    def subscribe(self, event_type: type, handler: Handler) -> None:
        self._subscribers[event_type].append(handler)

    async def publish(self, event: Any) -> None:
        for handler in self._subscribers.get(type(event), []):
            await handler(event)

event_bus = EventBus()
