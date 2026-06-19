from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver

from .state import MedicalState
from .nodes.supervisor import supervisor_node
from .nodes.diagnostic_agent import diagnostic_agent_node
from .nodes.physician_review import physician_review_node
from .nodes.report_agent import report_agent_node


def route_supervisor(state: MedicalState) -> str:
    """Route based on supervisor's decision."""
    next_step = state.get("next", "diagnostic_agent")
    if next_step == "FINISH":
        return END
    return next_step


def build_graph():
    builder = StateGraph(MedicalState)

    # Add nodes
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("diagnostic_agent", diagnostic_agent_node)
    builder.add_node("physician_review", physician_review_node)
    builder.add_node("report_agent", report_agent_node)

    # Entry point
    builder.add_edge(START, "supervisor")

    # Supervisor routes to agents
    builder.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "diagnostic_agent": "diagnostic_agent",
            "physician_review": "physician_review",
            "report_agent": "report_agent",
            END: END,
        }
    )

    # After each agent → back to supervisor
    builder.add_edge("diagnostic_agent", "supervisor")
    builder.add_edge("physician_review", "supervisor")
    builder.add_edge("report_agent", "supervisor")

    # Memory checkpointer for Human-in-the-Loop
    memory = MemorySaver()

    graph = builder.compile(
        checkpointer=memory,
        interrupt_before=["physician_review"],  # HITL interrupt
    )

    return graph


# Singleton graph instance
medical_graph = build_graph()