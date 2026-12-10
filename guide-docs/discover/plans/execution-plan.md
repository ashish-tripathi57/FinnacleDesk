# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool. The new code will:
- Define an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Create a helper function to read and parse `data/expense_claims.csv`
- Implement the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Reads the asker_id from `ctx.request_context.meta` using `asker_id_from(ctx)`
  - Raises an error if asker_id is None
  - Loads all claims from the CSV
  - Filters to claims where employee_id matches asker_id
  - Sorts by expense_date descending
  - Returns as JSON

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py`
   - Verifies the tool exists
   - Checks privacy (employees see only their own claims)
   - Checks sorting (newest expense_date first)
   - Checks all fields are present
   - Checks no inputs are accepted
   - Checks error when asker is missing
   - Checks empty list for unknown employees

2. **Integration tests:** 
   - `uv run tools_check.py --as E017` - should show only EXP-0033
   - `uv run tools_check.py --as E012` - should show EXP-0031 and EXP-0027

3. **Quality checks:** `uv run check.py` - runs all project checks

## What We Will Not Do

- **No changes to existing files:** `mcp_runtime.py`, `handler.py`, `tests/test_module3a.py`, and data files remain unchanged
- **No authentication/authorization logic:** The desk already handles who is asking; we just read it
- **No pagination:** Return all matching claims (the data set is small)
- **No caching:** Each call reads the CSV fresh (simple and correct for this module)
- **No validation of CSV data:** Assume the CSV is well-formed
- **No employee.csv lookup:** We don't need to verify the employee exists; unknown IDs get an empty list
- **No new dependencies:** Use only Python's standard `csv` module and existing imports

## Order of Work

1. Write the empty Pydantic input model
2. Write a helper function to load claims from CSV
3. Write the tool function with proper error handling
4. Run all tests and verify success criteria
