from __future__ import annotations

import contextlib
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import content_routes, health_routes, review_routes, websocket_routes
from app.core.config.settings import get_settings
from app.core.exceptions.exceptions import PlatformError
from app.core.exceptions.handlers import generic_error_handler, platform_error_handler
from app.core.logging.logger import configure_logging, get_logger
from app.data.cache.redis_cache import close_redis_client

logger = get_logger(__name__)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    configure_logging()
    settings = get_settings()
    logger.info("application_startup", env=settings.app_env, version=settings.app_version)

    # Pre-warm the LangGraph checkpointer connection
    try:
        from app.services.orchestration.graph_service.graph_builder import get_graph
        await get_graph()
        logger.info("langgraph_ready")
    except Exception as exc:
        logger.warning("langgraph_warmup_failed", error=str(exc))

    yield

    from app.services.orchestration.graph_service.graph_builder import close_checkpointer

    await close_checkpointer()
    await close_redis_client()
    logger.info("application_shutdown")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Enterprise Multi-Agent AI Platform for Intelligent Content Review and Approval. "
            "Powered by LangGraph, FastAPI, and Redis."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    app.add_exception_handler(PlatformError, platform_error_handler)
    app.add_exception_handler(Exception, generic_error_handler)

    # API routes
    prefix = "/api/v1"
    app.include_router(health_routes.router, prefix=prefix)
    app.include_router(content_routes.router, prefix=prefix)
    app.include_router(review_routes.router, prefix=prefix)

    # WebSocket routes (no /api/v1 prefix so WS URL is cleaner)
    app.include_router(websocket_routes.router, prefix="/api/v1")

    @app.get("/", include_in_schema=False)
    async def root():
        return {"message": settings.app_name, "version": settings.app_version, "docs": "/docs"}

    return app


app = create_app()
