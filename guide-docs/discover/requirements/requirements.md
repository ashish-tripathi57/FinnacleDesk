# Module 3a Requirements: The Claims Tool

## Goal
Add `get_my_expense_claims` to the MCP server in `finnacle_mcp_server/server.py` so that employees can retrieve their own expense claims through the AI desk, with strict privacy protection: an employee sees only their own claims, never anyone else's.

## Functional Requirements

### FR1: Return only the asker's claims
The tool must read who is asking from `ctx.request_context.meta.asker_id` (set by the desk, never by the AI model) and return only the expense claims where `employee_id` matches that asker. Claims are loaded from `data/expense_claims.csv` and filtered to the asker's ID.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033. `test_claims_come_newest_first` checks that E012 sees only their two claims (EXP-0031, EXP-0027) and no one else's.

### FR2: Sort claims newest first
Claims are returned in descending order by `expense_date`, so the claim with the most recent expense date appears first in the list.

**Test:** `test_claims_come_newest_first` checks that E012's claims come back as [EXP-0031, EXP-0027], which have expense dates of 2026-12-02 and 2026-11-20 respectively.

### FR3: Return all CSV fields in JSON format
Each claim is returned as a JSON object with these fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates stay as YYYY-MM-DD strings, amounts as numbers (in rupees), and empty fields as empty strings.

**Test:** `test_each_claim_has_the_described_fields` checks that all eight fields exist and that `expense_date` is formatted as "2026-12-07".

### FR4: Accept no inputs from the model
The tool must have no input parameters, enforced by a Pydantic model with no fields. This prevents the AI model from specifying an employee ID in the tool's arguments, ensuring it cannot ask for someone else's claims.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

### FR5: Refuse calls with no asker
If `asker_id` is missing from the request's `_meta` (meaning `getattr(ctx.request_context.meta, "asker_id", None)` returns None), the tool must raise an error with a message that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting meta and checks that it fails with "asker" in the error message.

### FR6: Handle unknown employees gracefully
If the asker_id doesn't match any employee in the claims data (for example, a new employee who hasn't filed claims yet), return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 and expects an empty list.

## Guardrails

### GR1: The asker must come from the system, never from the model
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this in `mcp_runtime.py` when it calls the tool. The AI model writes the tool's arguments, so the tool gives it no input parameter where it could name an employee.

**Enforcement:** The Pydantic input model has no fields. The tool reads the asker only from `ctx.request_context.meta`, which the model never sees or controls.

**Test:** `test_the_tool_takes_no_inputs` confirms the tool accepts no arguments. `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify that employees see only their own data.

### GR2: Keep given files unchanged
The given files (`mcp_runtime.py`, `tests/test_module3a.py`, `data/expense_claims.csv`, `data/employees.csv`) must not be changed. Only `finnacle_mcp_server/server.py` is modified.

**Enforcement:** Code changes are limited to adding the new tool function in `server.py` only.

**Test:** Manual review that only `server.py` has changed.

### GR3: Log to standard error only
The MCP server communicates with the desk over standard output using the MCP protocol. Any print to stdout breaks the connection. All logging must use `logger` (which writes to stderr).

**Enforcement:** The tool uses `logger.info()` for logging, never `print()`. The existing `search_handbook` tool shows this pattern.

**Test:** Manual review that no print statements exist in the new code.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module3a.py` passes all tests
2. `uv run tools_check.py --as E017` shows EXP-0033 and no other employee's claims
3. `uv run tools_check.py --as E012` shows only E012's two claims (EXP-0031, EXP-0027)
4. `uv run check.py` passes every check
