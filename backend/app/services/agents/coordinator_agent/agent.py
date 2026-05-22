from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def coordinator_node(state: ContentWorkflowState) -> dict:
    """Parse content request and prepare task brief for specialist agents."""
    logger.info("Coordinator: parsing request for task_id=%s", state["task_id"])

    # TODO: invoke LLM to extract content constraints (type, tone, audience, channel)
    return {
        "audit_trail": [
            {
                "event": "coordinator_complete",
                "task_id": state["task_id"],
                "content_type": state["content_type"],
            }
        ]
    }
