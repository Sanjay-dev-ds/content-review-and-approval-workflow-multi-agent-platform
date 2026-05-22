from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def writer_node(state: ContentWorkflowState) -> dict:
    """Draft or revise content based on the current brief and any reviewer failures."""
    logger.info("Writer: drafting content for task_id=%s", state["task_id"])

    # TODO: invoke LLM with style guide and any rejection notes targeting this agent
    draft = f"[STUB DRAFT] Content for request: {state['content_request']}"

    return {
        "current_draft": draft,
        "audit_trail": [{"event": "writer_complete", "task_id": state["task_id"]}],
    }
