# Requirement Verification Questions: Module 3a

## Q1: Error handling for missing asker
When a call arrives with no asker_id in _meta, how should the tool respond?

**Options:**
- A) Return an empty list of claims (treating it as an unknown employee)
- B) Raise an error with a message that says the asker is missing ✓ **Recommended**
- C) Log a warning and return all claims
- D) Other (please describe)

**Reason:** The test `test_a_call_with_no_asker_is_refused` expects an error with "asker" in the message. This protects against bugs where the desk forgets to set the asker.

[Answer]:B

---

## Q2: Unknown employee behavior
When an employee ID in asker_id doesn't exist in employees.csv or has no claims, what should the tool return?

**Options:**
- A) Return an empty list [] ✓ **Recommended**
- B) Return a JSON error object {"error": "Employee not found"}
- C) Raise an exception
- D) Other (please describe)

**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This handles new employees who haven't filed claims yet.

[Answer]:A

---

## Q3: CSV file error handling
If data/expense_claims.csv is missing or unreadable, what should the tool do?

**Options:**
- A) Raise an exception immediately when the tool is called ✓ **Recommended**
- B) Return an empty list
- C) Return a JSON error message
- D) Other (please describe)

**Reason:** A missing data file is a system error that should be caught early. The exception will show in logs and the tool call will fail clearly.

[Answer]:A

---

## Q4: Date field format
The CSV has dates like "2026-12-07". Should the tool return them as-is or parse them?

**Options:**
- A) Return as strings in YYYY-MM-DD format, exactly as in the CSV ✓ **Recommended**
- B) Parse to date objects and serialize to ISO format
- C) Parse to Unix timestamps
- D) Other (please describe)

**Reason:** The test `test_each_claim_has_the_described_fields` checks for "2026-12-07" as a string. Keeping them as strings avoids timezone issues and matches the requirement format.

[Answer]: A

---

## Q5: Amount field format
The CSV has amounts as plain numbers (e.g., 650). Should we add currency symbols or formatting?

**Options:**
- A) Return as numbers exactly as in the CSV ✓ **Recommended**
- B) Return as strings with rupee symbol "₹650"
- C) Return as formatted strings "650.00"
- D) Other (please describe)

**Reason:** JSON handles numbers natively. The requirement says "amounts in rupees" to explain the unit to the AI model, but the data format should stay numeric for calculations.

[Answer]:A

---

## Q6: Empty decided_by field handling
The CSV has an empty decided_by field for pending claims (EXP-0033). How should this appear in the JSON?

**Options:**
- A) Return as empty string "" ✓ **Recommended**
- B) Return as null
- C) Omit the field entirely for pending claims
- D) Other (please describe)

**Reason:** Keeping the field present with an empty string is simpler and matches CSV behavior. The status field already indicates "pending".

[Answer]: A

---

## Assumptions

1. **CSV structure is stable:** The columns in expense_claims.csv won't change order, and all required fields exist.

2. **Employee ID is case-sensitive:** E017 and e017 are different. The data uses uppercase format.

3. **Sort key is submitted_on:** "Newest first" means sorting by submitted_on date descending, since that's when the claim entered the system.

4. **All CSV fields are returned:** Every column in the CSV becomes a field in the JSON output, including decided_by even when empty.

5. **No pagination needed:** The tool returns all matching claims. For this module's data (at most 2 claims per employee), this is fine.

6. **CSV is UTF-8 encoded:** Standard Python CSV reading assumes UTF-8.
