
from fastapi import APIRouter, HTTPException
import httpx

from app.schemas.chat import ChatRequest, ChatResponse
from app.routing.rule_router import route_query
from app.services.llm_client import generate_response
from app.core.config import settings


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    # Step 1: Decide which model to use
    decision = route_query(request.message)

    # Step 2: Select the model
    selected_model = (
        settings.LIGHT_MODEL
        if decision.model_tier == "light"
        else settings.POWERFUL_MODEL
    )

    print(f"Selected model: {selected_model}")

    try:
        # Step 3: Generate response
        answer = await generate_response(
            model=selected_model,
            user_message=request.message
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

    # Step 4: Return response and routing metadata
    return ChatResponse(
        answer=answer,
        model_tier=decision.model_tier,
        selected_model=selected_model,
        routing_reason=decision.reason,
        matched_rule=decision.matched_rule
    )
