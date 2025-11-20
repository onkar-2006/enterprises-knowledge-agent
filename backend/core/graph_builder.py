from langgraph.graph import StateGraph, START, END
from typing import Callable, Any
from .agent_state import AgentState
from .nodes import route_tool_or_rag, tool_call_handler_node, retrieve_node, generate_node
from ...logger import setup_logger

log = setup_logger(__name__)


# --- Graph Assembly ---

def build_agent_graph():
    """
    Assembles and compiles the LangGraph StateGraph for the Enterprise Knowledge Agent.

    """
    log.info("Building LangGraph workflow...")
    workflow = StateGraph(AgentState)

    # 1. Define Nodes
    workflow.add_node("router", route_tool_or_rag)
    workflow.add_node("tool_call", tool_call_handler_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)

    # 2. Define Edges and Conditionals

    # Entry Point
    workflow.add_edge(START, "router")

    # Conditional Edges from the Router (The Decision Point)
    workflow.add_conditional_edges(
        "router",
        lambda state: state["next_step"],
        {
            "RAG": "retrieve",
            "TOOL_CALL": "tool_call",
            "GENERATE": "generate",
        }
    )

    # Edges leading to Final Generation
    workflow.add_edge("tool_call", "generate")  # Tool results -> Synthesize
    workflow.add_edge("retrieve", "generate")  # Retrieval results -> Synthesize

    # Exit Point
    workflow.add_edge("generate", END)

    # 3. Compile the graph
    app = workflow.compile()
    log.info("LangGraph workflow compiled successfully.")

    return app


# Global instance of the Agent Graph
agent_graph = build_agent_graph()