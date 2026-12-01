from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, Depends, Header, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from uuid import UUID, uuid4

from app.database import engine, Base, get_db, Plant, IdempotencyRecord, PlantCreate, PlantResponse, PlantListResponse
from app.events import event_bus

class ProblemDetail(Exception):
    def __init__(self, status: int, title: str, detail: str = None):
        self.status = status
        self.title = title
        self.detail = detail

async def problem_detail_handler(request, exc):
    return JSONResponse(
        status_code=exc.status,
        content={"type": "about:blank", "title": exc.title, "status": exc.status, "detail": exc.detail},
        media_type="application/problem+json"
    )

router = APIRouter(prefix="/api/v1/plants", tags=["plants"])

@router.post("", response_model=PlantResponse, status_code=201)
def create_plant(
    data: PlantCreate,
    idempotency_key: UUID = Header(..., alias="Idempotency-Key"),
    user_id: UUID = Header(default=uuid4(), alias="X-User-Id"),
    db: Session = Depends(get_db),
):
    existing = db.query(IdempotencyRecord).filter_by(key=str(idempotency_key)).first()
    if existing:
        plant = db.query(Plant).filter_by(id=existing.entity_id).first()
        if plant:
            return plant
        raise ProblemDetail(409, "Idempotency conflict", "Request already processed")

    plant = Plant(user_id=user_id, name=data.name, species=data.species, photo_url=data.photo_url)
    db.add(plant)
    db.flush()
    db.add(IdempotencyRecord(key=str(idempotency_key), entity_id=plant.id))
    db.commit()
    db.refresh(plant)
    
    event_bus.publish("plant.created", {
        "eventId": str(uuid4()),
        "eventType": "PlantAdded",
        "payload": {"plantId": str(plant.id), "name": plant.name}
    })
    return plant

@router.get("", response_model=PlantListResponse)
def list_plants(
    user_id: UUID = Header(default=uuid4(), alias="X-User-Id"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = db.query(Plant).filter(Plant.user_id == user_id)
    total = query.count()
    items = query.order_by(Plant.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return PlantListResponse(items=items, total=total, page=page, size=size)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        pass  # БД недоступна (например, в тестах) — это нормально
    yield

app = FastAPI(title="Plant Service", version="1.0.0", lifespan=lifespan)
app.add_exception_handler(ProblemDetail, problem_detail_handler)
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok", "service": "plant-service"}