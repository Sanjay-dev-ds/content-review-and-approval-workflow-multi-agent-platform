import json
from typing import Any

from app.datamodels.state.workflow_state import ContentWorkflowState
from app.websocket.connection_manager.manager import ConnectionManager
from app.core.logging.logger import get_logger

logger = get_logger(__name__)

# Node execution events surfaced to the frontend
_STREAMED_EVENT_TYPES = {
    "on_chain_start",
    "on_chain_end",
    "on_tool_start",
    "on_tool_end",
    "on_chat_model_start",
    "on_chat_model_end",
}


async def stream_graph_execution(
    graph: Any,
    initial_state: ContentWorkflowState,
    config: dict,
    connection_manager: ConnectionManager,
) -> None:
    """Run the compiled graph and push streaming events to the WebSocket client."""
    task_id = initial_state["task_id"]
    logger.info("Streaming graph execution for task_id=%s", task_id)

    await connection_manager.send_event(
        task_id, {"type": "workflow_started", "task_id": task_id}
    )

    try:
        async for event in graph.astream_events(
            initial_state, config=config, version="v2"
        ):
            event_type: str = event.get("event", "")
            if event_type not in _STREAMED_EVENT_TYPES:
                continue

            payload = {
                "type": event_type,
                "name": event.get("name"),
                "run_id": event.get("run_id"),
                "data": _safe_data(event.get("data", {})),
            }
            await connection_manager.send_event(task_id, payload)

    except Exception as exc:
        logger.exception("Graph execution error for task_id=%s", task_id)
        await connection_manager.send_event(
            task_id, {"type": "workflow_error", "task_id": task_id, "error": str(exc)}
        )
        return

    await connection_manager.send_event(
        task_id, {"type": "workflow_complete", "task_id": task_id}
    )


def _safe_data(data: Any) -> Any:
    """Strip non-serialisable objects from event data."""
    try:
        json.dumps(data)
        return data
    except (TypeError, ValueError):
        return str(data)
