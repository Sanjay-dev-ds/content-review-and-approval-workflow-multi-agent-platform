from __future__ import annotations

from typing import Literal, Optional

from langgraph.graph import END, StateGraph
from langgraph.checkpoint.redis.aio import AsyncRedisSaver

from app.core.config.settings import get_settings
from app.core.constants.constants import (
    DECISION_APPROVED,
    NODE_COMPLIANCE,
    NODE_COORDINATOR,
    NODE_HUMAN_GATE,
    NODE_ORCHESTRATOR,
    NODE_PUBLISHER,
    NODE_RESEARCHER,
    NODE_REVIEWER,
    NODE_WRITER,
    VERDICT_ACCEPTED,
)
from app.core.logging.logger import get_logger
from app.schemas.state.graph_state import GraphState
from app.services.agents.compliance_agent.agent import compliance_node
from app.services.agents.coordinator_agent.agent import coordinator_node
from app.services.agents.human_gate.gate import human_gate_node, process_human_decision
from app.services.agents.publisher_agent.agent import publisher_node
from app.services.agents.researcher_agent.agent import researcher_node
from app.services.agents.reviewer_agent.agent import reviewer_node
from app.services.agents.writer_agent.agent import writer_node
from app.services.orchestration.state_management.state_manager import orchestrator_node

logger = get_logger(__name__)

_compiled_graph = None
_checkpointer: Optional[AsyncRedisSaver] = None
_checkpointer_cm = None


def _route_after_coordinator(state: GraphState) -> str:
    return NODE_WRITER


def _route_after_writer(state: GraphState) -> str:
    return NODE_RESEARCHER


def _route_after_researcher(state: GraphState) -> str:
    return NODE_COMPLIANCE


def _route_after_compliance(state: GraphState) -> str:
    return NODE_REVIEWER


def _route_after_reviewer(state: GraphState) -> Literal["human_gate", "orchestrator"]:
    reviewer_output = state.get("reviewer_output") or {}
    verdict = reviewer_output.get("verdict", "rejected")

    if verdict == VERDICT_ACCEPTED:
        return NODE_HUMAN_GATE
    return NODE_ORCHESTRATOR


def _route_after_orchestrator(
    state: GraphState,
) -> Literal["writer", "researcher", "compliance", "human_gate"]:
    """
    Circuit breaker: escalate to human gate if max iterations reached
    or a criterion is repeatedly failing.
    """
    iterations = state.get("review_iterations", 0)
    max_iterations = state.get("max_review_iterations", 5)
    escalate_threshold = state.get("escalate_on_repeat_failure", 3)
    failure_counts = state.get("criteria_failure_counts", {})

    if iterations >= max_iterations:
        logger.warning("max_iterations_reached", task_id=state["task_id"], iterations=iterations)
        return NODE_HUMAN_GATE

    for criterion, count in failure_counts.items():
        if count >= escalate_threshold:
            logger.warning(
                "criterion_repeatedly_failing",
                task_id=state["task_id"],
                criterion=criterion,
                count=count,
            )
            return NODE_HUMAN_GATE

    # Route to the agent responsible for the highest-severity failure
    reviewer_output = state.get("reviewer_output") or {}
    failures = reviewer_output.get("failures", [])
    if failures:
        first_failure_agent = failures[0].get("agent", "writer")
        agent_node_map = {
            "writer": NODE_WRITER,
            "researcher": NODE_RESEARCHER,
            "compliance": NODE_COMPLIANCE,
        }
        return agent_node_map.get(first_failure_agent, NODE_WRITER)

    return NODE_WRITER


def _route_after_human_gate(
    state: GraphState,
) -> Literal["publisher", "orchestrator"]:
    decision = state.get("human_decision")
    if decision == DECISION_APPROVED:
        return NODE_PUBLISHER
    return NODE_ORCHESTRATOR


async def get_checkpointer() -> AsyncRedisSaver:
    global _checkpointer, _checkpointer_cm
    if _checkpointer is None:
        settings = get_settings()
        _checkpointer_cm = AsyncRedisSaver.from_conn_string(settings.redis_url)
        _checkpointer = await _checkpointer_cm.__aenter__()
        logger.info("redis_checkpointer_initialized", url=settings.redis_url)
    return _checkpointer


async def close_checkpointer() -> None:
    global _checkpointer, _checkpointer_cm
    if _checkpointer_cm is not None:
        await _checkpointer_cm.__aexit__(None, None, None)
        _checkpointer = None
        _checkpointer_cm = None
        logger.info("redis_checkpointer_closed")


async def get_graph():
    """Build and return the compiled LangGraph workflow with Redis checkpointing."""
    global _compiled_graph
    if _compiled_graph is not None:
        return _compiled_graph

    checkpointer = await get_checkpointer()

    builder = StateGraph(GraphState)

    # Register nodes
    builder.add_node(NODE_COORDINATOR, coordinator_node)
    builder.add_node(NODE_WRITER, writer_node)
    builder.add_node(NODE_RESEARCHER, researcher_node)
    builder.add_node(NODE_COMPLIANCE, compliance_node)
    builder.add_node(NODE_REVIEWER, reviewer_node)
    builder.add_node(NODE_ORCHESTRATOR, orchestrator_node)
    builder.add_node(NODE_HUMAN_GATE, human_gate_node)
    builder.add_node(NODE_PUBLISHER, publisher_node)

    # Entry point
    builder.set_entry_point(NODE_COORDINATOR)

    # Sequential pipeline edges
    builder.add_edge(NODE_COORDINATOR, NODE_WRITER)
    builder.add_edge(NODE_WRITER, NODE_RESEARCHER)
    builder.add_edge(NODE_RESEARCHER, NODE_COMPLIANCE)
    builder.add_edge(NODE_COMPLIANCE, NODE_REVIEWER)

    # Conditional routing after reviewer
    builder.add_conditional_edges(
        NODE_REVIEWER,
        _route_after_reviewer,
        {NODE_HUMAN_GATE: NODE_HUMAN_GATE, NODE_ORCHESTRATOR: NODE_ORCHESTRATOR},
    )

    # Orchestrator routes back to agents or escalates
    builder.add_conditional_edges(
        NODE_ORCHESTRATOR,
        _route_after_orchestrator,
        {
            NODE_WRITER: NODE_WRITER,
            NODE_RESEARCHER: NODE_RESEARCHER,
            NODE_COMPLIANCE: NODE_COMPLIANCE,
            NODE_HUMAN_GATE: NODE_HUMAN_GATE,
        },
    )

    # Human gate routes to publisher or back to orchestrator
    builder.add_conditional_edges(
        NODE_HUMAN_GATE,
        _route_after_human_gate,
        {NODE_PUBLISHER: NODE_PUBLISHER, NODE_ORCHESTRATOR: NODE_ORCHESTRATOR},
    )

    # Publisher terminates
    builder.add_edge(NODE_PUBLISHER, END)

    # Compile with Redis checkpointer; interrupt BEFORE human_gate so the
    # graph pauses and waits for the human decision to be injected.
    _compiled_graph = builder.compile(
        checkpointer=checkpointer,
        interrupt_before=[NODE_HUMAN_GATE],
    )

    logger.info("langgraph_compiled")
    return _compiled_graph
