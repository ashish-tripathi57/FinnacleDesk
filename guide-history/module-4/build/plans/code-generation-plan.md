# Code Generation Plan: Module 4

## Implementation Steps

### Step 1: Import datetime
- [x] Add `from datetime import date, datetime` to the imports (date is already imported)
- [x] This provides date parsing and date arithmetic for the deadline check

### Step 2: Helper - Normalize vendor name
- [x] Create inline logic to normalize a vendor string: strip whitespace, convert to lowercase, collapse multiple spaces to single spaces
- [x] This normalization will be used when building the duplicate set and when checking the current claim

### Step 3: Parse expense_date to date object
- [x] Parse `claim["expense_date"]` from "YYYY-MM-DD" string to datetime.date using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] This allows date arithmetic for the age check

### Step 4: Build duplicate detection set
- [x] Create a set of (normalized_vendor, expense_date) tuples from earlier_claims
- [x] For each earlier claim, normalize its vendor and add the tuple to the set
- [x] This gives O(1) lookup for duplicate detection

### Step 5: Check FIN-001 - Meal limit
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit: `rules["meal_limit"].get(grade)`
- [x] If grade not in meal_limit dict, limit is None
- [x] Compare `claim["amount"]` <= limit if limit exists
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<description>", "passed": <bool>}`
- [x] The "checked" field describes what was compared: amount, limit, grade

### Step 6: Check FIN-003 - Deadline
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare age <= `rules["max_age_days"]` (30)
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": "<description>", "passed": <bool>}`
- [x] The "checked" field describes the age calculation and limit

### Step 7: Check FIN-008 - Duplicate
- [x] Normalize the current claim's vendor
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "<description>", "passed": <bool>}`
- [x] The "checked" field describes the vendor, date, and whether a match was found

### Step 8: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else if FIN-003 failed (past deadline): decision = "refused", decided_by = "FIN-003"
- [x] Else if all three checks passed: decision = "approved", decided_by = "AUTO-001"
- [x] Else (FIN-001 failed or unknown grade): decision = "manager_review", decided_by = ""
- [x] This logic follows the priority: duplicates win over deadline, refusals win over manager review, approval only when all pass

### Step 9: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": [fin001_check, fin003_check, fin008_check]}`
- [x] The checks list is in order: FIN-001, FIN-003, FIN-008

### Step 10: Remove the NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line
- [x] The function now returns the proper result dict

## Testing Approach

After implementation:
1. Run `uv run pytest tests/test_module4.py -v` to see detailed test results
2. If any test fails, read the assertion error to understand what the test expected vs. what was returned
3. Fix the logic and re-run tests
4. Once module 4 tests pass, run `uv run pytest` for all tests
5. Run the integration test with RC-14
6. Run `uv run check.py` for code quality

## Code Quality Checks

- Use clear variable names: `normalized_vendor`, `expense_date_obj`, `age_days`, `duplicate_set`
- Keep the function pure: no side effects, no external calls
- Format the "checked" strings consistently with clear descriptions
- Handle edge cases: empty grade, missing limit, empty earlier_claims
