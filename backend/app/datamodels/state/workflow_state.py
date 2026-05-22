from typing import Annotated, Any, Optional
from operator import add
from typing_extensions import TypedDict


class ContentWorkflowState(TypedDict):
    task_id: str
    content_type: str
    content_request: str

    draft_id: str
    current_draft: str

    review_iterations: int
    max_review_iterations: int
    criteria_failure_counts: dict[str, int]

    reviewer_score: Optional[int]
    reviewer_verdict: Optional[str]
    reviewer_failures: list[dict[str, Any]]

    human_decision: Optional[str]   # "approved" | "changes_requested"
    human_comments: Optional[str]

    audit_trail: Annotated[list[dict[str, Any]], add]  # append-only
    publish_metadata: dict[str, Any]
