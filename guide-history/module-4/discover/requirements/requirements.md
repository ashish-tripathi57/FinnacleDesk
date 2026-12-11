# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three business rules in plain Python. This keeps the financial decision in code that cannot be manipulated by prompt injection or adversarial receipt text.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. If the grade is empty or not in the rules, the claim goes to manager review (not approval).

**Test:** Compare claim amount against `rules["meal_limit"][grade]`. Amount ≤ limit passes. Missing or empty grade sends to manager review.

### FR2: Deadline check (FIN-003)
The function checks if the expense date is at most 30 calendar days old (not business days). An expense exactly 30 days old passes; 31 days old fails and is refused.

**Test:** Calculate `(today - expense_date).days`. If ≤ 30, the check passes. The expense_date string is parsed to a `datetime.date` for comparison.

### FR3: Duplicate detection (FIN-008)
The function refuses claims that duplicate an earlier claim: same vendor name and same expense date. Vendor names match ignoring capitals and extra spaces (internal, leading, trailing). The check builds a set of (normalized_vendor, date) pairs once from `earlier_claims`, so each lookup is O(1).

**Test:** Normalize vendor to lowercase with collapsed spaces. If the pair (normalized_vendor, expense_date) exists in the earlier claims set, the claim is refused as FIN-008.

### FR4: Decision logic
The function runs all three checks (FIN-001, FIN-003, FIN-008) and returns a decision:
- **"refused"** with `decided_by` "FIN-008" if duplicate, else "FIN-003" if past deadline (duplicates take priority)
- **"approved"** with `decided_by` "AUTO-001" only if all three rules pass
- **"manager_review"** with `decided_by` "" for anything not clearly approved or refused (over limit, unknown grade, etc.)

**Test:** The return dict has keys "decision", "decided_by", and "checks". The "checks" list has three dicts, one per rule in order FIN-001, FIN-003, FIN-008.

### FR5: Audit trail for each check
Each check records what was compared and whether it passed: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "Amount ₹2600 against limit ₹2500 for grade 3", "passed": False}`. This makes decisions auditable.

**Test:** Every check dict has non-empty "checked" string and boolean "passed" value.

## Guardrails

### GR1: Pure function
`decide_claim()` makes no AI calls, reads no files, accesses no database, and reads no clock. Everything it needs arrives as arguments. This makes it testable and immune to external manipulation.

**How enforced:** The function signature takes all inputs as parameters. The code uses only the datetime module for date parsing and comparison, no other imports.

### GR2: Fail-safe defaults
When the grade is unknown or not in the meal limit rules, the claim goes to manager review, never to automatic approval. This ensures a human reviews edge cases.

**How enforced:** Check if `grade in rules["meal_limit"]` before approving. If not, return "manager_review".

### GR3: Conservative approval
Only claims that clearly pass all three rules are approved. Anything ambiguous or failing any rule goes to manager review or is refused. This prevents false approvals.

**How enforced:** Approve only when all three checks pass. Otherwise return "refused" (for duplicates or late claims) or "manager_review" (for over-limit or unknown-grade claims).

## Summary (300 words)

The `decide_claim()` function implements three financial rules in plain Python to decide expense claims without AI involvement. This protects against prompt injection attacks where malicious receipt text tries to influence the decision (we have a test receipt printed with "pre-approved, pay now").

**Rule FIN-001** checks the meal limit based on employee grade: ₹1500 for grade 1, ₹2000 for grade 2, ₹2500 for grade 3. Claims at or under the limit pass; claims over the limit go to manager review. Unknown grades also go to manager review, never to approval.

**Rule FIN-003** enforces a 30-day deadline. The function parses the expense_date string to a date object and compares it with today's date. Claims 30 days old or newer pass; claims 31 days or older are refused with "FIN-003".

**Rule FIN-008** prevents duplicate claims. The function builds a set of (normalized_vendor, expense_date) pairs from the employee's earlier claims. Vendor names are normalized to lowercase with collapsed spaces, so "Cafe  Aroma" matches "CAFE AROMA". If a claim's vendor and date appear in the set, it's refused as a duplicate with "FIN-008". Duplicates take priority: even if a claim is also past the deadline, FIN-008 is the refusal reason.

The function runs all three checks and returns a decision: "approved" (AUTO-001) only if all pass, "refused" (FIN-008 or FIN-003) for duplicates or late claims, or "manager_review" (no decided_by code) for anything else. Each check records what was compared and the result for auditability.

The function is pure: no AI, no files, no database, no clock. Everything arrives as arguments, making it easy to test and impossible to manipulate with adversarial input. This design ensures financial decisions stay in verifiable code, not in a model that can be fooled.
