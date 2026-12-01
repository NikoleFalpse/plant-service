from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
import asyncio
import json
import httpx

from app.database import engine, Base, get_db, CarePlan, CarePlanResponse
from app.events import event_bus

async def listen_to_diagnosis_events():
    pubsub = event_bus.subscribe("diagnosis.completed")
    for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            await process_diagnosis(data)

async def process_diagnosis(event: dict):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://llm-mock:8000/api/v1/generate",
                json={"prompt": f"Care plan for: {event['payload']['diagnosis']}"},
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
            
            event_bus.publish("care.plan.generated", {
                "eventId": str(__import__('uuid').uuid4()),
                "eventType": "CarePlanGenerated",
                "payload": {
                    "diagnosis": event["payload"]["diagnosis"],
                    "recommendations": result["response"]
                }
            })
    except Exception as e:
        event_bus.publish("care.plan.failed", {
            "eventId": str(__import__('uuid').uuid4()),
            "eventType": "CarePlanGenerationFailed",
            "payload": {"reason": str(e)}
        })

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    asyncio.create_task(listen_to_diagnosis_events())
    yield

app = FastAPI(title="Care Service", version="1.0.0", lifespan=lifespan)

@app.get("/api/v1/care/plants/{plant_id}/plan", response_model=CarePlanResponse)
def get_care_plan(plant_id: UUID, db: Session = Depends(get_db)):
    plan = db.query(CarePlan).filter_by(plant_id=plant_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Care plan not found")
    return plan

@app.get("/health")
def health():
    return {"status": "ok", "service": "care-service"}