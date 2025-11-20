from langgraph.graph.message import AnyMessage
from langchain_core.messages import  ToolMessage, AIMessage
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from typing import Callable, Any, List, Union
from sqlalchemy.orm import Session
from ..services.vector_store import qdrant_service  # <-- NEW IMPORT
from ..config import settings
from .agent_state import AgentState
from ..tools import ALL_TOOLS
from logger import setup_logger
from ..services.database import get_db, execute_read_query  # For SQL execution

log = setup_logger(__name__)
# --- Setup LLM for Routing and Generation ---
llm = ChatGroq(
    api_key=settings.llm.groq_api_key.get_secret_value(),
    model=settings.llm.model_name
)


# Define the Router Prompt
SYSTEM_PROMPT = """
You are a highly efficient Enterprise Knowledge Agent. Your primary goal is to determine 
if the user's request requires a specific action (using one of the provided tools) or
requires information retrieval from internal knowledge documents (RAG).

1. If the query clearly relates to PTO balance, policy status, invoice status, email sending, 
   or structured database data retrieval, you MUST select the appropriate tool.
2. If the query asks about general company policies, internal processes, or definitions, 
   you MUST NOT use a tool and should signal 'RAG'.
3. Always try to fulfill the request in one step, either via RAG or Tool-Calling.
"""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
    ]
)

# Bind Tools to the LLM (The Router)
router_llm = llm.bind_functions(ALL_TOOLS)
router_chain = prompt | router_llm



def route_tool_or_rag(state: AgentState) -> AgentState:
    """Decides the next step: Tool Call or RAG."""
    log.info("---EXECUTING ROUTER NODE---")
    latest_message = state["messages"][-1]

    # Invoke the LLM Router
    response = router_chain.invoke({"input": latest_message.content})

    if response.tool_calls:
        tool_calls = response.tool_calls

        # Update state with the requested tool calls
        state["messages"].append(response)  # Append AI message with tool calls
        state["next_step"] = "TOOL_CALL"

        log.info(f"Router Decision: TOOL_CALL - Requested {len(tool_calls)} tools.")

    else:
        # LLM did not request a tool, proceed to RAG (internal document search)
        state["next_step"] = "RAG"
        # Append the final answer if the LLM generated it directly without RAG/Tool
        if response.content:
            state["messages"].append(response)
            state["next_step"] = "GENERATE"  # Go straight to END

        log.info(f"Router Decision: {state['next_step']}")

    return state


def tool_call_handler_node(state: AgentState) -> AgentState:
    """Executes the tool calls requested by the LLM and returns the results."""
    log.info("---EXECUTING TOOL CALL HANDLER---")

    messages = state["messages"]
    last_message = messages[-1]

    tool_map = {tool.name: tool for tool in ALL_TOOLS}
    tool_messages: List[ToolMessage] = []

    if not last_message.tool_calls:
        log.warning("Tool handler called without tool calls requested.")
        return {"next_step": "GENERATE"}

    # 1. Iterate through all requested tool calls
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_call_id = tool_call["id"]

        log.info(f"Processing Tool Call: {tool_name} (ID: {tool_call_id})")

        tool_to_run = tool_map.get(tool_name)
        if not tool_to_run:
            result = f"Error: Tool '{tool_name}' not found."

        # 2. Handle Specialized SQL Tool Execution
        elif tool_name == "execute_sql_query":

            # Sub-LLM prompt for SQL generation (using the table schema defined earlier)
            sql_prompt_template = """
            You are a secure SQL query generator. Your task is to translate a plain English
            description into a valid, read-only MySQL SELECT query against the 
            'EmployeeDirectory' table. DO NOT use DELETE, UPDATE, or INSERT.

            Table Schema: 
            CREATE TABLE EmployeeDirectory (
                employee_id VARCHAR(10) PRIMARY KEY, first_name VARCHAR(50), 
                last_name VARCHAR(50), email VARCHAR(100), department VARCHAR(50), 
                job_title VARCHAR(100), pto_balance DECIMAL(4, 1), hire_date DATE
            );

            Input Description: {query_description}

            Generate only the raw SQL query.
            """
            sql_generator = ChatGroq(
                api_key=settings.llm.groq_api_key.get_secret_value(),
                model="llama3-8b-8192"
            )
            query_description = tool_args.get("query_description", "")
            raw_sql_query = sql_generator.invoke(
                sql_prompt_template.format(query_description=query_description)
            ).content.strip()

            log.info(f"Generated SQL: {raw_sql_query}")

            try:
                # Execute the generated SQL query securely using the service
                db_session_generator = get_db()
                db = next(db_session_generator)
                query_result = execute_read_query(db, raw_sql_query)
                result = query_result

            except Exception as e:
                result = f"SQL Execution Error: Could not run query. Error: {e}"

            finally:
                try:
                    db_session_generator.close()
                except Exception:
                    pass

        # 3. Handle Generic Tools (HR, Finance, Email)
        else:
            try:
                # Execute the standard Python tool function
                result = tool_to_run.invoke(tool_args)
            except Exception as e:
                result = f"Tool Execution Error: Failed to run {tool_name}. Error: {e}"

        # 4. Create a ToolMessage to send result back to LLM
        tool_messages.append(
            ToolMessage(
                content=result,
                tool_call_id=tool_call_id,
                name=tool_name,
            )
        )
        log.info(f"Tool {tool_name} execution complete.")

    # 5. Update State
    state["messages"].extend(tool_messages)

    # Go back to the LLM for final answer generation using the tool results
    return {"messages": state["messages"], "next_step": "GENERATE"}


def retrieve_node(state: AgentState) -> AgentState:
    """
    [Placeholder Node] Executes the Retrieval Augmented Generation (RAG) search.
    """
    log.info("---EXECUTING RETRIEVAL NODE (RAG)---")
    # --- Actual RAG logic goes here (using your vector_store.py service) ---

    # For now, it returns a placeholder document list
    placeholder_doc = Document(page_content="RAG search not yet implemented. Please implement vector_store.py.")

    return {"retrieved_documents": [placeholder_doc], "next_step": "GENERATE"}



def generate_node(state: AgentState) -> AgentState:
    """
    Synthesizes the final answer using the full message history and retrieved documents.
    """
    log.info("---EXECUTING GENERATION NODE---")

    # 1. Define the final generation prompt
    generation_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are the Enterprise Knowledge Agent. Synthesize the final answer using "
                "the current conversation history, retrieved context, and any tool results provided. "
                "If tool results contain errors, explain the error clearly to the user. "
                "Be concise and professional."
                "\n\nRetrieved Context:\n{context}"
            ),
            ("placeholder", "{messages}"),  # LangChain will format messages correctly
        ]
    ).partial(context="\n".join([d.page_content for d in state.get("retrieved_documents", [])]))

    # 2. Invoke the final LLM chain (without tools bound)
    final_chain = generation_prompt | llm

    final_response = final_chain.invoke({"messages": state["messages"]})

    # 3. Update State with the final AI response
    state["messages"].append(final_response)

    # This is the end of the turn
    return {"messages": state["messages"]}



def retrieve_node(state: AgentState) -> AgentState:
    """
    Executes the Retrieval Augmented Generation (RAG) search using Qdrant.
    """
    log.info("---EXECUTING RETRIEVAL NODE (RAG)---")

    # 1. Get the latest user message
    user_message = state["messages"][-1].content

    # 2. Call the Qdrant service
    retrieved_docs = qdrant_service.retrieve_documents(query=user_message, k=5)

    # 3. Update the state
    return {
        "retrieved_documents": retrieved_docs,
        "next_step": "GENERATE"
    }