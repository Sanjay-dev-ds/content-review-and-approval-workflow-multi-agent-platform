from fastapi import WebSocket
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    """Singleton registry of active WebSocket connections keyed by task_id."""

    def __init__(self) -> None:
        self._connections: dict[str, WebSocket] = {}

    async def connect(self, task_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[task_id] = websocket
        logger.info("WebSocket connected for task_id=%s", task_id)

    def disconnect(self, task_id: str) -> None:
        self._connections.pop(task_id, None)
        logger.info("WebSocket disconnected for task_id=%s", task_id)

    async def send_event(self, task_id: str, event: dict) -> None:
        ws = self._connections.get(task_id)
        if ws is None:
            return
        try:
            await ws.send_json(event)
        except Exception:
            logger.warning("Failed to send event to task_id=%s", task_id)
            self.disconnect(task_id)


connection_manager = ConnectionManager()
