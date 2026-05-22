from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.connection_manager.manager import connection_manager
from app.core.logging.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{task_id}")
async def workflow_stream(websocket: WebSocket, task_id: str) -> None:
    """Stream graph execution events for the given task_id."""
    await connection_manager.connect(task_id, websocket)
    try:
        # Keep connection alive; events are pushed by the streaming service
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(task_id)
