from typing import TypedDict, List, Union
from langchain_core.documents import Document
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

# Define the Agent's State (the core data structure tracked by the LangGraph)
class AgentState(TypedDict):
    """
    Represents the state of the conversation and the graph execution.
    This dict is passed between every node in the LangGraph workflow.
    """

    # 1. Conversation History (Primary element)
    # Stores the chronological record of Human, AI, and Tool interaction.
    # The LangGraph updates this list continuously.
    messages: List[Union[HumanMessage, AIMessage, ToolMessage, BaseMessage]]

    # 2. Retrieval Context (RAG output)
    # Stores documents retrieved from the VectorDB (if the RAG path is taken).
    retrieved_documents: List[Document]

    # 3. Tool Interaction (Tool Call Request)
    # Stores the structure of the tool(s) the LLM decided to call.
    # e.g., [{'name': 'execute_sql_query', 'args': {'description': '...'}, 'id': '...'}]
    tool_calls: List[dict]

    # 4. Control Flow (Used for conditional routing)
    # This determines the next step in the graph.
    # Possible values determined by the Router: "RAG", "TOOL_CALL", "GENERATE"
    next_step: str

    # 5. Tool Output (The result from a completed tool execution)
    # Optional field to store simplified tool result if needed, though results
    # are primarily communicated via ToolMessage appended to 'messages'.
    # tool_output: str