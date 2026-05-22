from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def human_gate_node(state: ContentWorkflowState) -> dict:
    """Pause for human approval.

    In production this node sends a notification and waits (via interrupt) for
    the human decision endpoint to resume the thread.  The stub auto-approves
    so the skeleton can run end-to-end without a human in the loop.
    """
    logger.info("HumanGate: awaiting human decision for task_id=%s", state["task_id"])

    # TODO: call send_review_notification, then use LangGraph interrupt() to pause
    # and wait for POST /api/v1/content/{task_id}/decision to resume the thread.
    decision = state.get("human_decision") or "approved"
    comments = state.get("human_comments", "")

    return {
        "human_decision": decision,
        "human_comments": comments,
        "audit_trail": [
            {
                "event": "human_gate_decision",
                "task_id": state["task_id"],
                "decision": decision,
            }
        ],
    }
