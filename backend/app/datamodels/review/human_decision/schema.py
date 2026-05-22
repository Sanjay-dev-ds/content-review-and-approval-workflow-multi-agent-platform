from typing import Literal
from pydantic import BaseModel


class HumanDecision(BaseModel):
    task_id: str
    decision: Literal["approved", "changes_requested"]
    comments: str = ""
