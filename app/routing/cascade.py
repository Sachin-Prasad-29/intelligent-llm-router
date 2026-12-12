
from dataclasses import dataclass

from app.core.config import settings
from app.routing.evaluator import evaluate_answer
from app.services.llm_client import generate_response


@dataclass
class CascadeResult:
    answer: str
    initial_model: str
    selected_model: str
    escalated: bool
    evaluation_score: float
    evaluation_reason: str


ESCALATION_THRESHOLD = 0.75


async def generate_with_cascade(
    user_query: str,
) -> CascadeResult:

    # Step 1: Generate an answer using the lightweight model
    initial_answer = await generate_response(
        model=settings.LIGHT_MODEL,
        user_message=user_query,
    )

    # Step 2: Evaluate the generated answer
    evaluation = await evaluate_answer(
        user_query=user_query,
        generated_answer=initial_answer,
    )

    # Step 3: Return the lightweight answer if acceptable
    if (
        evaluation.is_acceptable
        and evaluation.score >= ESCALATION_THRESHOLD
    ):
        return CascadeResult(
            answer=initial_answer,
            initial_model=settings.LIGHT_MODEL,
            selected_model=settings.LIGHT_MODEL,
            escalated=False,
            evaluation_score=evaluation.score,
            evaluation_reason=evaluation.reason,
        )

    # Step 4: Escalate to the powerful model
    powerful_answer = await generate_response(
        model=settings.POWERFUL_MODEL,
        user_message=user_query,
    )

    return CascadeResult(
        answer=powerful_answer,
        initial_model=settings.LIGHT_MODEL,
        selected_model=settings.POWERFUL_MODEL,
        escalated=True,
        evaluation_score=evaluation.score,
        evaluation_reason=evaluation.reason,
    )
