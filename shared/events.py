"""
Мок RabbitMQ — in-memory event bus.
В продакшене заменяется на pika / aio-pika.
"""
import asyncio
import json
import logging
from datetime import datetime
from typing import Callable, Dict, List, Any
from dataclasses import dataclass, field

logger = logging.getLogger("event_bus")


@dataclass
class Event:
    event_type: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source: str = ""

    def to_dict(self) -> dict:
        return {
            "event_type": self.event_type,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
        }


class MockEventBus:
    """In-memory замена RabbitMQ для демонстрации."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._subscribers: Dict[str, List[Callable]] = {}
            cls._instance._published: List[Event] = []
        return cls._instance

    async def publish(self, event: Event):
        """Публикация события (аналог producer.publish)."""
        self._published.append(event)
        logger.info(f"[EventBus] Published: {event.event_type} from {event.source}")
        logger.debug(f"[EventBus] Payload: {json.dumps(event.payload, default=str)}")

        # Уведомляем подписчиков
        subscribers = self._subscribers.get(event.event_type, [])
        for callback in subscribers:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
            except Exception as e:
                logger.error(f"[EventBus] Handler error for {event.event_type}: {e}")

    def subscribe(self, event_type: str, callback: Callable):
        """Подписка на событие (аналог consumer.bind)."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)
        logger.info(f"[EventBus] Subscribed to {event_type}")

    def get_published(self) -> List[Event]:
        return self._published

    def clear(self):
        self._published.clear()
        self._subscribers.clear()


# Имена событий
EVENT_DIAGNOSIS_COMPLETED = "DiagnosisCompleted"
EVENT_PLANT_ADDED = "PlantAdded"
EVENT_CARE_PLAN_GENERATED = "CarePlanGenerated"
EVENT_NOTIFICATION_SENT = "NotificationSent"
EVENT_REMINDER_TRIGGERED = "ReminderTriggered"