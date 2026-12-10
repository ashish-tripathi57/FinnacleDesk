"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


def _load_expense_claims() -> list[dict]:
    """Load all expense claims from data/expense_claims.csv.
    
    Returns a list of dictionaries with fields: claim_id, employee_id, expense_date,
    vendor, category, amount (as int), status, decided_by, submitted_on.
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert amount from string to int
            row["amount"] = int(row["amount"])
            claims.append(row)
    return claims


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Retrieve the expense claims of the employee who is calling this tool.
    
    This tool takes NO input parameters. It automatically returns the claims belonging to 
    the employee making the request.
    
    Returns: A JSON list of expense claim objects, sorted by expense_date newest first.
    Each claim has these fields:
    - claim_id (string): unique claim identifier, e.g. "EXP-0033"
    - employee_id (string): the employee who filed the claim, e.g. "E012"
    - expense_date (string): date of the expense in YYYY-MM-DD format, e.g. "2026-12-07"
    - vendor (string): where the expense was incurred, e.g. "Cafe Aroma"
    - category (string): type of expense, e.g. "meal" or "local_conveyance"
    - amount (number): expense amount in rupees, e.g. 1840
    - status (string): claim status, e.g. "approved" or "pending"
    - decided_by (string): who approved/rejected, or empty string if pending
    - submitted_on (string): date claim was submitted in YYYY-MM-DD format, e.g. "2026-12-02"
    
    If the employee has no claims, returns an empty list [].
    """
    # Read who is asking from the request metadata
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request meta: cannot determine whose claims to return")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Validate that no input was provided (the model cannot specify an employee)
    GetMyExpenseClaimsInput()
    
    # Load all claims and filter to this employee
    all_claims = _load_expense_claims()
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Sort by expense_date descending (newest first)
    sorted_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(sorted_claims, ensure_ascii=False)
