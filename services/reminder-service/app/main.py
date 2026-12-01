from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.orm import Session
import asyncio
import json
from datetime import datetime, timedelta

from app.database import engine, Base, get_db, ReminderTask, SessionLocal
from app.events import event_bus

async def listen_to_care_events():
    pubsub = event_bus.subscribe("care.plan.generated")
    for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            await process_care_plan(data)

async def process_care_plan(event: dict):
    db = SessionLocal()
    try:
        task = ReminderTask(
            plant_id=__import__('uuid').uuid4(),
            action="water",
            scheduled_at=datetime.now() + timedelta(days=3)
        )
        db.add(task)
        db.commit()
        
        event_bus.publish("reminder.created", {
            "eventId": str(__import__('uuid').uuid4()),
            "eventType": "ReminderCreated",
            "payload": {"action": task.action, "scheduledAt": task.scheduled_at.isoformat()}
        })
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    asyncio.create_task(listen_to_care_events())
    yield

app = FastAPI(title="Reminder Service", version="1.0.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "service": "reminder-service"}