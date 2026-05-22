import asyncio
import uuid

from fastapi import APIRouter, HTTPException, Request

from app.api.v1.request_models.content_request import (
    ContentRequest,
    HumanDecisionRequest,
)
from app.api.v1.response_models.content_response import (
    ContentStatusResponse,
    ContentSubmitResponse,
)
from app.datamodels.state.workflow_state import ContentWorkflowState
from app.services.orchestration.streaming_service.streamer import (
    stream_graph_execution,
)
from app.websocket.connection_manager.manager import connection_manager

router = APIRouter(prefix="/content", tags=["content"])


def _build_initial_state(task_id: str, req: ContentRequest) -> ContentWorkflowState:
    return ContentWorkflowState(
        task_id=task_id,
        content_type=req.content_type,
        content_request=req.request,
        draft_id=str(uuid.uuid4()),
        current_draft="",
        review_iterations=0,
        max_review_iterations=5,
        criteria_failure_counts={},
        reviewer_score=None,
        reviewer_verdict=None,
        reviewer_failures=[],
        human_decision=None,
        human_comments=None,
        audit_trail=[],
        publish_metadata={},
    )


@router.post("", response_model=ContentSubmitResponse, status_code=202)
async def submit_content_request(request: Request, body: ContentRequest) -> ContentSubmitResponse:
    """Submit a new content creation request.

    Starts the LangGraph workflow in the background and returns a task_id.
    Connect to /ws/{task_id} to receive streaming execution events.
    """
    graph = request.app.state.graph
    task_id = str(uuid.uuid4())
    initial_state = _build_initial_state(task_id, body)
    config = {"configurable": {"thread_id": task_id}}

    asyncio.create_task(
        stream_graph_execution(graph, initial_state, config, connection_manager)
    )

    return ContentSubmitResponse(task_id=task_id, status="started")


@router.get("/{task_id}/status", response_model=ContentStatusResponse)
async def get_content_status(request: Request, task_id: str) -> ContentStatusResponse:
    """Fetch the latest persisted state for a running or completed workflow."""
    graph = request.app.state.graph
    config = {"configurable": {"thread_id": task_id}}

    snapshot = await graph.aget_state(config)
    if snapshot is None or not snapshot.values:
        raise HTTPException(status_code=404, detail="Task not found")

    state: ContentWorkflowState = snapshot.values
    verdict = state.get("reviewer_verdict")
    decision = state.get("human_decision")

    if state.get("publish_metadata", {}).get("status") == "published":
        status = "published"
    elif decision == "approved":
        status = "publishing"
    elif verdict == "accepted":
        status = "awaiting_human_approval"
    elif verdict == "rejected":
        status = "in_review"
    else:
        status = "running"

    return ContentStatusResponse(
        task_id=task_id,
        status=status,
        reviewer_score=state.get("reviewer_score"),
        reviewer_verdict=verdict,
        human_decision=decision,
        publish_metadata=state.get("publish_metadata", {}),
        audit_trail=state.get("audit_trail", []),
    )


@router.post("/{task_id}/decision", response_model=ContentSubmitResponse)
async def submit_human_decision(
    request: Request, task_id: str, body: HumanDecisionRequest
) -> ContentSubmitResponse:
    """Resume a workflow paused at the human gate with a human decision."""
    graph = request.app.state.graph
    config = {"configurable": {"thread_id": task_id}}

    snapshot = await graph.aget_state(config)
    if snapshot is None or not snapshot.values:
        raise HTTPException(status_code=404, detail="Task not found")

    await graph.aupdate_state(
        config,
        {
            "human_decision": body.decision,
            "human_comments": body.comments,
        },
    )

    asyncio.create_task(graph.ainvoke(None, config=config))

    return ContentSubmitResponse(task_id=task_id, status="resumed")
