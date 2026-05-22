from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def compliance_node(state: ContentWorkflowState) -> dict:
    """Scan draft against brand and legal policy rules."""
    logger.info("Compliance: scanning draft for task_id=%s", state["task_id"])

    # TODO: call policy_check tool and flag violations into shared state
    return {
        "audit_trail": [{"event": "compliance_complete", "task_id": state["task_id"]}]
    }
