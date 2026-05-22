from app.datamodels.state.workflow_state import ContentWorkflowState
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


def publisher_node(state: ContentWorkflowState) -> dict:
    """Push approved content to configured publish channels."""
    logger.info("Publisher: publishing content for task_id=%s", state["task_id"])

    # TODO: call cms_publish / social_post / send_email_campaign tools
    publish_metadata = {
        "status": "published",
        "channels": ["cms"],
        "draft_id": state["draft_id"],
    }

    return {
        "publish_metadata": publish_metadata,
        "audit_trail": [
            {
                "event": "publish_complete",
                "task_id": state["task_id"],
                "channels": publish_metadata["channels"],
            }
        ],
    }
