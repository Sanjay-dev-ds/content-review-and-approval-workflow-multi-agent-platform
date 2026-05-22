from pydantic import BaseModel, Field


class ContentRequest(BaseModel):
    content_type: str = Field(
        ..., examples=["blog", "social", "email"], description="Type of content to create"
    )
    request: str = Field(..., description="Natural-language content creation request")


class HumanDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(approved|changes_requested)$")
    comments: str = ""
