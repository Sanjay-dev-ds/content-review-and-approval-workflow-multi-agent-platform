from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)

# Default acceptance criteria thresholds (criterion → minimum score 0-100)
THRESHOLDS: dict[str, int] = {
    "factual_accuracy": 90,
    "brand_tone": 85,
    "policy_compliance": 100,
    "readability": 80,
    "completeness": 90,
}


def reviewer_node(state: ContentWorkflowState) -> dict:
    """Score draft against the acceptance criteria rubric.

    Returns 'accepted' when all criteria pass, otherwise 'rejected' with a
    structured failure list routed back to responsible agents.
    """
    logger.info("Reviewer: scoring draft for task_id=%s", state["task_id"])

    # TODO: invoke LLM with score_content tool per criterion
    # Stub: accept immediately so the skeleton workflow completes end-to-end
    score = 95
    verdict = "accepted"
    failures: list[dict] = []

    failure_counts = dict(state.get("criteria_failure_counts", {}))
    for f in failures:
        criterion = f["criterion"]
        failure_counts[criterion] = failure_counts.get(criterion, 0) + 1

    return {
        "reviewer_score": score,
        "reviewer_verdict": verdict,
        "reviewer_failures": failures,
        "criteria_failure_counts": failure_counts,
        "audit_trail": [
            {
                "event": "reviewer_complete",
                "task_id": state["task_id"],
                "verdict": verdict,
                "score": score,
            }
        ],
    }
