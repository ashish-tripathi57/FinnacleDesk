# Code Generation Plan: Module 3a

## File: `finnacle_mcp_server/server.py`

### Step 1: Add CSV import
- [x] Add `import csv` to the imports section at the top of the file
- [x] Add `from pathlib import Path` to support file path handling

### Step 2: Define the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class that extends `BaseModel`
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."
- [x] Leave the class body with only `pass` (no fields defined)

### Step 3: Create helper function to load claims from CSV
- [x] Define `_load_expense_claims() -> list[dict]` function
- [x] Calculate path to CSV: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read CSV with `csv.DictReader`
- [x] Return list of dictionaries with all CSV fields
- [x] Convert amount field from string to int
- [x] Keep all other fields as strings (including dates)

### Step 4: Implement the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model that includes:
  - What the tool does (retrieves the calling employee's expense claims)
  - States it takes no input
  - Lists all 8 fields with their formats (dates as YYYY-MM-DD, amounts in rupees)
  - States claims are sorted newest first by expense date

### Step 5: Implement tool body - read asker
- [x] Call `asker_id_from(ctx)` to get the asker_id
- [x] Check if asker_id is None
- [x] If None, raise `ValueError("No asker_id in request meta: cannot determine whose claims to return")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 6: Implement tool body - filter and sort claims
- [x] Call `_load_expense_claims()` to load all claims
- [x] Filter claims: `[c for c in all_claims if c["employee_id"] == asker_id]`
- [x] Sort filtered claims by expense_date descending: `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

### Step 7: Implement tool body - validate and return
- [x] Validate empty input with `GetMyExpenseClaimsInput()` (no arguments)
- [x] Return claims as JSON: `json.dumps(sorted_claims, ensure_ascii=False)`

### Step 8: Verify no print statements
- [x] Review all new code to confirm no `print()` calls exist
- [x] Confirm all logging uses `logger` only

## Verification Steps

After code is written:
- [x] Run `uv run pytest tests/test_module3a.py` - all tests must pass
- [x] Run `uv run tools_check.py --as E017` - must show only EXP-0033
- [x] Run `uv run tools_check.py --as E012` - must show EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` - all checks must pass
