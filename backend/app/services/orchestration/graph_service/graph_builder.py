from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.datamodels.state.workflow_state import ContentWorkflowState
from app.services.agents.compliance_agent.agent import compliance_node
from app.services.agents.coordinator_agent.agent import coordinator_node
from app.services.agents.human_gate.gate import human_gate_node
from app.services.agents.publisher_agent.agent import publisher_node
from app.services.agents.researcher_agent.agent import researcher_node
from app.services.agents.reviewer_agent.agent import reviewer_node
from app.services.agents.writer_agent.agent import writer_node
from app.core.logging.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Orchestrator node (dispatch layer, lives here to keep agents pure)
# ---------------------------------------------------------------------------

def orchestrator_node(state: ContentWorkflowState) -> dict:
    """Increment iteration counter and prepare for targeted agent re-runs.

    In a full implementation this node reads failures[].agent and uses Send()
    to fan out only to the responsible agents.  For the V1 skeleton it simply
    bumps the counter and lets the fixed fan-out edges re-run all three agents.
    """
    iteration = state["review_iterations"] + 1
    logger.info(
        "Orchestrator: dispatching iteration %d for task_id=%s",
        iteration,
        state["task_id"],
    )
    return {
        "review_iterations": iteration,
        "audit_trail": [
            {
                "event": "orchestrator_dispatch",
                "task_id": state["task_id"],
                "iteration": iteration,
                "failures": state.get("reviewer_failures", []),
            }
        ],
    }


# ---------------------------------------------------------------------------
# Conditional routing functions
# ---------------------------------------------------------------------------

def route_after_review(
    state: ContentWorkflowState,
) -> Literal["orchestrator", "human_gate"]:
    if state["reviewer_verdict"] == "accepted":
        return "human_gate"
    if state["review_iterations"] >= state["max_review_iterations"]:
        logger.warning(
            "Max review iterations reached for task_id=%s — escalating to human gate",
            state["task_id"],
        )
        return "human_gate"
    return "orchestrator"


def route_after_human_gate(
    state: ContentWorkflowState,
) -> Literal["publisher", "orchestrator"]:
    if state.get("human_decision") == "approved":
        return "publisher"
    return "orchestrator"


# ---------------------------------------------------------------------------
# Graph factory
# ---------------------------------------------------------------------------

def build_graph() -> StateGraph:
    builder = StateGraph(ContentWorkflowState)

    # Nodes
    builder.add_node("coordinator", coordinator_node)
    builder.add_node("writer", writer_node)
    builder.add_node("researcher", researcher_node)
    builder.add_node("compliance", compliance_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("human_gate", human_gate_node)
    builder.add_node("publisher", publisher_node)

    # Entry
    builder.add_edge(START, "coordinator")

    # Fan-out: coordinator → writer, researcher, compliance  (parallel)
    builder.add_edge("coordinator", "writer")
    builder.add_edge("coordinator", "researcher")
    builder.add_edge("coordinator", "compliance")

    # Fan-in: all three → reviewer  (LangGraph waits for all predecessors)
    builder.add_edge("writer", "reviewer")
    builder.add_edge("researcher", "reviewer")
    builder.add_edge("compliance", "reviewer")

    # reviewer → orchestrator (rejected) | human_gate (accepted / escalated)
    builder.add_conditional_edges("reviewer", route_after_review)

    # orchestrator → fan-out again for targeted re-work
    builder.add_edge("orchestrator", "writer")
    builder.add_edge("orchestrator", "researcher")
    builder.add_edge("orchestrator", "compliance")

    # human_gate → publisher (approved) | orchestrator (changes requested)
    builder.add_conditional_edges("human_gate", route_after_human_gate)

    builder.add_edge("publisher", END)

    return builder
