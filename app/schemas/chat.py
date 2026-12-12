
from enum import Enum
from pydantic import BaseModel, Field


class Complexity(str, Enum):
    SIMPLE = "SIMPLE"
    MEDIUM = "MEDIUM"
    COMPLEX = "COMPLEX"


class TaskType(str, Enum):
    GREETING = "GREETING"
    GENERAL_QA = "GENERAL_QA"
    TECHNICAL_EXPLANATION = "TECHNICAL_EXPLANATION"
    CODE_GENERATION = "CODE_GENERATION"
    DEBUGGING = "DEBUGGING"
    SYSTEM_DESIGN = "SYSTEM_DESIGN"
    COMPARISON = "COMPARISON"
    OTHER = "OTHER"


class ClassificationResult(BaseModel):
    complexity: Complexity
    task_type: TaskType
    reason: str = Field(min_length=1, max_length=300)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    answer: str
    complexity: Complexity
    task_type: TaskType
    model_tier: str
    selected_model: str
    classifier_model: str
    routing_reason: str
    route_source: str
    semantic_confidence: float
    top_similarity: float
    matched_examples: list[str]
    execution_strategy: str
    initial_model: str
    escalated: bool
    evaluation_score: float | None = None
    evaluation_reason: str | None = None


class EvaluationResult(BaseModel):
    is_acceptable: bool
    score: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1, max_length=500)
