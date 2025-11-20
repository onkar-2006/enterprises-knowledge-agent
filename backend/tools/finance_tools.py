from langchain_core.tools import tool
from ...logger import setup_logger

log = setup_logger(__name__)


@tool
def get_invoice_status(invoice_id: str) -> str:
    """
    Retrieves the current payment status (Paid, Pending, Overdue) and amount for a specific invoice ID.
    Requires the exact invoice_id (e.g., INV100055) as input.
    """
    log.info(f"Tool called: get_invoice_status for ID: {invoice_id}")

    # --- SIMULATED REAL-WORLD LOGIC ---
    # In a real system, this would make an authenticated API call to a Finance system (e.g., SAP, Oracle).

    if invoice_id == "INV882299":
        return "Invoice INV882299 for $1,250.00 is 'Pending' approval. Estimated payment date is 2025-12-01."
    elif invoice_id == "INV100055":
        return "Invoice INV100055 for $500.00 was 'Paid' on 2025-10-01. Payment reference: CHK-4521."
    elif invoice_id == "EXP2025-001":
        return "Invoice ID EXP2025-001 is not a recognized invoice format. Did you mean an Expense Report? Use 'check_expense_report_status' tool instead."
    else:
        return f"Invoice ID {invoice_id} not found in the Finance system. Please ensure the ID is correct."


# List of Finance tools
finance_tools = [get_invoice_status]