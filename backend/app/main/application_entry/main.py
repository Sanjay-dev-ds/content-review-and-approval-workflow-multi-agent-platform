from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from langgraph.checkpoint.memory import MemorySaver

from app.api.v1.routes.content_generation_routes import router as content_router
from app.api.v1.routes.health_routes import router as health_router
from app.core.config.settings import settings
from app.core.exceptions.handlers import generic_exception_handler
from app.core.logging.logger import get_logger
from app.services.orchestration.graph_service.graph_builder import build_graph
from app.websocket.websocket_handlers.handlers import router as ws_router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    checkpointer = MemorySaver()
    app.state.graph = build_graph().compile(checkpointer=checkpointer)
    logger.info("LangGraph compiled with in-process MemorySaver checkpointer")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(health_router, prefix="/api/v1")
app.include_router(content_router, prefix="/api/v1")
app.include_router(ws_router)
