from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4
import httpx

from app.events import event_bus

class AnalyzeRequest(BaseModel):
    photo_url: str
    analysis_type: str

class AnalyzeResponse(BaseModel):
    prediction: str
    confidence: float

app = FastAPI(title="Vision Service", version="1.0.0")

@app.post("/internal/v1/analyze", response_model=AnalyzeResponse)
async def analyze_photo(request: AnalyzeRequest):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://plant-id-mock:8000/api/v1/identify",
                timeout=10.0
            )
            response.raise_for_status()
            result = response.json()
            
            prediction = result["suggestions"][0]["plant_name"]
            confidence = result["suggestions"][0]["probability"]
            
            event_bus.publish("diagnosis.completed", {
                "eventId": str(uuid4()),
                "eventType": "DiagnosisCompleted",
                "payload": {
                    "photoUrl": request.photo_url,
                    "diagnosis": prediction,
                    "confidence": confidence
                }
            })
            
            return AnalyzeResponse(prediction=prediction, confidence=confidence)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/health")
def health():
    return {"status": "ok", "service": "vision-service"}