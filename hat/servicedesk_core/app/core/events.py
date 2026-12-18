from dataclasses import dataclass
from typing import Any, Callable, Coroutine, Dict, List, Type

@dataclass
class DomainEvent:
    pass

@dataclass
class TicketCreatedEvent(DomainEvent):
    ticket_id: int
    author_id: int
    priority: str

@dataclass
class TicketStatusChangedEvent(DomainEvent):
    ticket_id: int
    author_id: int
    old_status: str
    new_status: str

@dataclass
class SLABreachedEvent(DomainEvent):
    ticket_id: int
    author_id: int
    assignee_id: int | None

EventHandler = Callable[[Any], Coroutine[Any, Any, None]]

class EventBus:
    def __init__(self) -> None:
        self._subscribers: Dict[Type[DomainEvent], List[EventHandler]] = {}

    def subscribe(self, event_type: Type[DomainEvent], handler: EventHandler) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    async def publish(self, event: DomainEvent) -> None:
        handlers = self._subscribers.get(type(event), [])
        for handler in handlers:
            await handler(event)

event_bus = EventBus()
