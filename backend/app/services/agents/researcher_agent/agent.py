from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def researcher_node(state: ContentWorkflowState) -> dict:
    """Verify facts and supply citations for the current draft."""
    logger.info("Researcher: fact-checking for task_id=%s", state["task_id"])

    # TODO: call web_search / rag_query tools and annotate draft with citations
    return {
        "audit_trail": [{"event": "researcher_complete", "task_id": state["task_id"]}]
    }
