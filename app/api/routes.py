
from fastapi import APIRouter, HTTPException
import httpx
import json

from pydantic import ValidationError

from app.schemas.chat import ChatRequest, ChatResponse

from app.routing.classifier import (
    classify_query,
    select_model_tier,
)

from app.routing.semantic_router import classify_semantically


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

            # Step 2: Fall back to Milestone 2 classifier
            classification = await classify_query(
                request.message
            )

            route_source = "llm_fallback"

        # Step 3: Select model tier
        model_tier = select_model_tier(
            classification.complexity.value
        )

        # Step 4: Select actual response model
        selected_model = (
            settings.LIGHT_MODEL
            if model_tier == "light"
            else settings.POWERFUL_MODEL
        )

        # Step 5: Generate response
        answer = await generate_response(
            model=selected_model,
            user_message=request.message,
        )

        # Step 6: Return complete routing information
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
            detail="Invalid classification response"
        )
