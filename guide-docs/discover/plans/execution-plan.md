# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the implementation of the three rules:
- Parse the expense_date string to a datetime.date object
- Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for O(1) duplicate detection
- Check FIN-001: meal limit based on grade
- Check FIN-003: deadline (30 days old passes, 31 days old fails)
- Check FIN-008: duplicate detection using the set
- Determine the decision: "approved" (AUTO-001) if all pass, "refused" (FIN-008 or FIN-003) if duplicate or late, "manager_review" otherwise
- Return the dict with decision, decided_by, and the three checks

## Tests to Run

### Module 4 tests
Run `uv run pytest tests/test_module4.py` to verify the eleven test cases:
- Claim passing all three rules → approved AUTO-001
- Exactly at meal limit → approved
- One rupee over limit → manager_review
- Limit depends on grade (1500/2000/2500)
- Unknown grade → manager_review
- 30 days old → approved
- 31 days old → refused FIN-003
- Duplicate vendor and date → refused FIN-008
- Same vendor, different date → approved (not duplicate)
- Duplicate wins over deadline when both fail
- Each check has "checked" and "passed" fields

### All tests
Run `uv run pytest` to confirm earlier modules still pass.

### Integration test
Run the desk with receipt RC-14:
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` (reads receipt, shows confirmation)
2. `uv run ask.py "Yes, file it" --as E012` (should respond "Approved automatically (AUTO-001)")

### Code quality
Run `uv run check.py` to verify all quality checks pass.

## What We Will Not Do

- Change the locked test file `tests/test_module4.py`
- Modify the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Add database calls, file reads, or AI calls inside `decide_claim()`
- Create a user interface for the decision logic
- Add logging or debugging output inside the pure function
- Optimize beyond the required set-based duplicate detection (premature optimization)

## Work Units

This is one unit of work:
1. Implement the three rules in `decide_claim()` with the checks list and decision logic
2. Run the tests and fix any failures
3. Run the integration test with RC-14
4. Run check.py

## Order of Implementation

1. Write helper logic for vendor normalization (lowercase, collapse spaces)
2. Parse expense_date to datetime.date
3. Build the duplicate detection set from earlier_claims
4. Implement check FIN-001: meal limit
5. Implement check FIN-003: deadline
6. Implement check FIN-008: duplicate
7. Determine decision and decided_by based on check results
8. Return the result dict
9. Test and fix any issues
