from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="LLM Mock")

class GenerateRequest(BaseModel):
    prompt: str

@app.post("/api/v1/generate")
async def generate(request: GenerateRequest):
    return {
        "response": "Рекомендуется полив каждые 3 дня, опрыскивание листьев раз в неделю."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)