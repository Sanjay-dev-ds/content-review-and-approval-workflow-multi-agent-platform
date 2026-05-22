from typing import Literal
from pydantic import BaseModel


class CriterionFailure(BaseModel):
    criterion: str
    agent: str
    note: str
    severity: Literal["block", "warn"]


class ReviewerOutput(BaseModel):
    verdict: Literal["accepted", "rejected"]
    score: int
    failures: list[CriterionFailure] = []
