
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    answer: str
    model_tier: str
    selected_model: str
    routing_reason: str
    matched_rule: str
