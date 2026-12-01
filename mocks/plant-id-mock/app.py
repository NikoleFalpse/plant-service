from fastapi import FastAPI

app = FastAPI(title="Plant.id API Mock")

@app.post("/api/v1/identify")
async def identify():
    return {
        "suggestions": [
            {"plant_name": "Monstera deliciosa", "probability": 0.95}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)