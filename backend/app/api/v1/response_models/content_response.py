from typing import Any, Optional
from pydantic import BaseModel


class ContentSubmitResponse(BaseModel):
    task_id: str
    status: str


class ContentStatusResponse(BaseModel):
    task_id: str
    status: str
    reviewer_score: Optional[int] = None
    reviewer_verdict: Optional[str] = None
    human_decision: Optional[str] = None
    publish_metadata: dict[str, Any] = {}
    audit_trail: list[dict[str, Any]] = []
