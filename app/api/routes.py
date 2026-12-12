
from fastapi import APIRouter, HTTPException
import httpx
import json

from pydantic import ValidationError

from app.schemas.chat import ChatRequest, ChatResponse

from app.routing.classifier import (
    classify_query,
)

from app.routing.semantic_router import classify_semantically

from app.routing.cascade import generate_with_cascade

from app.services.llm_client import generate_response

from app.core.config import settings


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:

        # Step 1: Try semantic routing using ChromaDB
        semantic_result = classify_semantically(
            request.message
        )

        if semantic_result.classification is not None:

            classification = semantic_result.classification

            route_source = "chroma"

        else:
            # Fall back to LLM-based classification
            classification = await classify_query(
                request.message
            )

            route_source = "llm_fallback"

        # Step 2: Select execution strategy
        complexity = classification.complexity.value

        evaluation_score = None
        evaluation_reason = None
        escalated = False

        if complexity == "SIMPLE":

            # Simple request: use light model directly
            execution_strategy = "direct_light"

            selected_model = settings.LIGHT_MODEL
            initial_model = settings.LIGHT_MODEL

            answer = await generate_response(
                model=selected_model,
                user_message=request.message,
            )

        elif complexity == "MEDIUM":

            # Medium request: use model cascading
            execution_strategy = "cascade"

            cascade_result = await generate_with_cascade(
                user_query=request.message
            )

            answer = cascade_result.answer
            initial_model = cascade_result.initial_model
            selected_model = cascade_result.selected_model
            escalated = cascade_result.escalated

            evaluation_score = cascade_result.evaluation_score
            evaluation_reason = cascade_result.evaluation_reason

        else:

            # Complex request: use powerful model directly
            execution_strategy = "direct_powerful"

            selected_model = settings.POWERFUL_MODEL
            initial_model = settings.POWERFUL_MODEL

            answer = await generate_response(
                model=selected_model,
                user_message=request.message,
            )

        # Step 3: Determine final model tier
        model_tier = (
            "light"
            if selected_model == settings.LIGHT_MODEL
            else "powerful"
        )

        # Step 4: Return response with routing metadata
        return ChatResponse(
            answer=answer,

            complexity=classification.complexity,
            task_type=classification.task_type,

            model_tier=model_tier,
            selected_model=selected_model,
            classifier_model=(
                settings.LIGHT_MODEL
                if route_source == "llm_fallback"
                else "not_used"
            ),

            routing_reason=classification.reason,
            route_source=route_source,

            semantic_confidence=semantic_result.confidence,
            top_similarity=semantic_result.top_similarity,
            matched_examples=semantic_result.matched_examples,

            execution_strategy=execution_strategy,
            initial_model=initial_model,
            escalated=escalated,
            evaluation_score=evaluation_score,
            evaluation_reason=evaluation_reason,
        )

    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM provider returned HTTP {exc.response.status_code}"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to LLM provider"
        )

    except (
        json.JSONDecodeError,
        ValidationError,
        ValueError,
    ):
        raise HTTPException(
            status_code=502,
            detail="Invalid classification or evaluation response"
        )
