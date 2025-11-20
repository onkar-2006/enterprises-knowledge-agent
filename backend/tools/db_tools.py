from langchain_core.tools import tool
from typing import Optional
from ...logger import setup_logger

log = setup_logger(__name__)

@tool
def execute_sql_query(query_description: str, columns: Optional[str] = None) -> str:
    """
    Executes a **read-only** SQL query against the enterprise MySQL database.
    Use this tool to retrieve structured data like employee records, sales figures,
    inventory counts, or user activity logs.

    The 'query_description' must clearly state the information needed in plain English
    (e.g., 'Get the email and department for employee E1001').
    The optional 'columns' argument can specify required columns
    (e.g., 'employee_id, department, pto_balance').

    **DO NOT** generate the SQL code yourself. The tool will handle the translation
    and secure execution automatically.
    """
    # This function acts as the **interface** for the LLM.
    # The actual execution will happen in the LangGraph's Tool Call Handler Node
    # which will import and use the logic from backend.services.database.py.

    log.info(f"Tool request received: execute_sql_query for description: '{query_description}'")

    # We return a placeholder string here. The actual LangGraph handler will invoke
    # the real database service and return the query result.
    return "SQL_QUERY_REQUESTED"

# List of new database tools
db_tools = [execute_sql_query]