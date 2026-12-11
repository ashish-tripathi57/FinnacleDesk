# Requirements Verification Questions: Module 4

## Questions

### 1. Rule execution order and short-circuiting
When checking the three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), should we stop at the first failure, or should we always run all three checks and report all results?

**Options:**
A. Stop at the first failing rule and return immediately (for example, if FIN-001 fails, don't check FIN-003 or FIN-008)
B. Run all three checks every time, then decide based on the results (all checks appear in the result)
C. Run checks in order, but duplicates (FIN-008) always win over deadline (FIN-003) failures
D. Other (please describe)

**Recommended:** B - The tests show that all three checks should appear in the result, and the test "a_duplicate_wins_over_the_deadline" suggests we check all rules but give priority to FIN-008 when multiple rules fail.

[Answer]:B

---

### 2. Vendor normalization details
When comparing vendor names for duplicates (ignoring capitals and extra spaces), should "Cafe  Aroma" match "CAFE AROMA" and also "café aroma" (with accent)?

**Options:**
A. Normalize only spaces (collapse multiple spaces to one) and case (convert to lowercase or uppercase)
B. Also remove all punctuation (hyphens, periods, commas)
C. Also normalize accented characters (é → e, ñ → n)
D. Other (please describe)

**Recommended:** A - The task says "ignoring capitals and extra spaces" explicitly. Unless Indian vendor names commonly use accents or punctuation that could cause false matches, we should follow the specification exactly.

[Answer]:A

---

### 3. Date parsing format
The claim's `expense_date` arrives as a string in "YYYY-MM-DD" format. Should we handle invalid date strings gracefully?

**Options:**
A. Assume the date is always valid YYYY-MM-DD format (since earlier code validated it)
B. If the date string is invalid, treat it as failing the deadline check (manager_review)
C. If the date string is invalid, raise an exception
D. Other (please describe)

**Recommended:** A - Since `claim_decision.py` gathers the data and earlier modules handle the receipt reading, we can assume the date format is already validated before reaching `decide_claim()`.

[Answer]:A

---

### 4. Edge case: Same vendor, same date, different amounts
If an employee has an earlier claim for "Cafe Aroma" on "2026-12-07" for ₹1000, and now submits another claim for "Cafe Aroma" on "2026-12-07" for ₹500, should this be refused as a duplicate?

**Options:**
A. Yes, same vendor and date is always a duplicate (rule FIN-008 as written)
B. No, only if the amount also matches
C. Send to manager_review instead of refusing
D. Other (please describe)

**Recommended:** A - The rule FIN-008 description says "same vendor and date" with no mention of amount. This catches legitimate duplicates (submitting the same receipt twice) even if the employee changes the amount.

[Answer]:A

---

### 5. Empty or missing grade
When an employee's grade is an empty string "" or not found, should we:

**Options:**
A. Send to manager_review (since there's no known meal limit for that grade)
B. Refuse the claim
C. Use a default limit (like grade 1's limit)
D. Other (please describe)

**Recommended:** A - The task says "anything not clearly fine goes to manager_review, never to approval" and specifically mentions "no limit known for the grade" as an example. The test confirms this: `test_no_known_limit_for_the_grade_goes_to_the_manager`.

[Answer]:A

---

### 6. Check result details
Each check should record `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. What level of detail should the "checked" field contain?

**Options:**
A. Just the values (e.g., "2600 against 2500")
B. Full context with labels (e.g., "Amount ₹2600 against limit ₹2500 for grade 3")
C. Brief labels (e.g., "amount ₹2600, limit ₹2500")
D. Other (please describe)

**Recommended:** B - The test checks that "check['checked']" is truthy (not empty), and looking at `claim_decision.py`, the guardrail checks have descriptive strings like "category read from the receipt: meal". Full context makes the decision auditable.

[Answer]:B

---

## Assumptions

1. **Date comparison:** The age calculation is calendar days, not business days. A claim dated 30 calendar days before today passes; 31 calendar days fails.

2. **Exact limits:** "At or under" means less than or equal to (≤). The test confirms: `test_exactly_at_the_meal_limit_passes` with amount=2500 when the limit is 2500.

3. **Priority order:** When multiple rules fail, the return value prioritizes duplicates (FIN-008) over deadline (FIN-003), as confirmed by test `test_a_duplicate_wins_over_the_deadline`.

4. **Vendor matching:** The comparison is case-insensitive and space-normalized, treating internal spaces the same (one or many). Leading and trailing spaces should also be stripped.

5. **Empty earlier_claims:** If the employee has no earlier claims, the duplicate check always passes.

6. **Return format:** The function returns a dict with exactly three keys: "decision", "decided_by", and "checks". The "checks" value is a list of three dicts, one for each rule, in the order FIN-001, FIN-003, FIN-008.
