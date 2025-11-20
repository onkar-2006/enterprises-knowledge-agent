from .db_tools import execute_sql_query
from .hr_tools import get_pto_balance, check_policy_status
from .finance_tools import get_invoice_status
from .email_tools import send_email_notification  # <-- NEW IMPORT


ALL_TOOLS = [
    # 1. Database Tool (Structured Data Retrieval)
    execute_sql_query,
    # 2. HR Tools (Internal Status Checks)
    get_pto_balance,
    check_policy_status,
    # 3. Finance Tool (Internal Status Checks)
    get_invoice_status,
    # 4. Email Tool (External Action/Communication)
    send_email_notification,  # <-- ADDED THE EMAIL TOOL
]

# Ensure that all tools are accessible when importing from the 'tools' package
__all__ = [
    "ALL_TOOLS",
    "execute_sql_query",
    "get_pto_balance",
    "check_policy_status",
    "get_invoice_status",
    "send_email_notification",
]

