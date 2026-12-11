
from fastapi import APIRouter, HTTPException
import httpx
import json
from pydantic import ValidationError

from app.schemas.chat import ChatRequest, ChatResponse
from app.routing.classifier import (
    classify_query,
    select_model_tier,
)
from app.services.llm_client import generate_response
from app.core.config import settings


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:
        # Step 1: Classify the incoming request
        classification = await classify_query(request.message)

        # Step 2: Select the model tier
        model_tier = select_model_tier(
            classification.complexity.value
        )

        # Step 3: Select the actual model
        selected_model = (
            settings.LIGHT_MODEL
            if model_tier == "light"
            else settings.POWERFUL_MODEL
        )

        # Step 4: Generate the actual response
        answer = await generate_response(
            model=selected_model,
            user_message=request.message,
        )

        # Step 5: Return answer and routing metadata
        return ChatResponse(
            answer=answer,
            complexity=classification.complexity,
            task_type=classification.task_type,
            model_tier=model_tier,
            selected_model=selected_model,
            classifier_model=settings.LIGHT_MODEL,
            routing_reason=classification.reason,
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

    except (json.JSONDecodeError, ValidationError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="The classifier returned an invalid classification"
        )
