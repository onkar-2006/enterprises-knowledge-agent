from langchain_core.tools import tool
from typing import Optional
from ...logger import setup_logger

log = setup_logger(__name__)


@tool
def get_pto_balance(employee_id: str) -> str:
    """
    Returns the current Paid Time Off (PTO) balance for a specific employee.
    Use this tool for queries about vacation days or sick leave remaining.
    The employee_id must be provided explicitly (e.g., E4567).
    """
    log.info(f"Tool called: get_pto_balance for ID: {employee_id}")

    # --- SIMULATED REAL-WORLD LOGIC ---
    # In a real system, this would make an authenticated API call to an HRIS (e.g., Workday, SuccessFactors).

    if employee_id == "E4567":
        return "Employee E4567 has 12.5 vacation days and 3 sick days remaining. Next accrual date: 2026-01-01."
    elif employee_id == "E1001":
        return "Employee E1001 has 5.0 vacation days and 5 sick days remaining. Note: 3 days are set to expire next quarter."
    else:
        return f"Error: Could not find PTO balance for employee ID {employee_id}. Please verify the employee ID."


@tool
def check_policy_status(policy_name: str) -> str:
    """
    Checks the current status (e.g., Active, Draft, Archived) and key dates of an official company policy.
    Use this for queries regarding policy validity, changes, or versions.
    """
    log.info(f"Tool called: check_policy_status for policy: {policy_name}")
    policy_name = policy_name.lower().strip()

    if "remote work" in policy_name:
        return "The Remote Work Policy is currently 'Active', Version 3.1. It was last revised on 2024-05-10. Draft 4.0 is pending final executive approval."
    elif "expense report" in policy_name:
        return "The Expense Report Policy is 'Active', last updated 2024-01-15. No pending revisions."
    else:
        return f"Policy status for '{policy_name}' not found. Please search RAG for document content."


# List of HR tools
hr_tools = [get_pto_balance, check_policy_status]