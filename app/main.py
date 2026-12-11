
from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Intelligent LLM Router",
    description="Rule-based multi-model routing system",
    version="1.0.0"
)

app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "healthy"}
