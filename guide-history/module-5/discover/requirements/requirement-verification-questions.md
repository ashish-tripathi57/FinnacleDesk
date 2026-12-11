# Module 5: Requirement verification questions

## Question 1: Token expiry timing
When a token's expiry timestamp equals the current time (`now == expires_at`), should it be considered expired or still valid?

**Options:**
- A. Expired (at or after the expiry means expired) **[RECOMMENDED]**
- B. Still valid (only strictly after the expiry means expired)
- C. Other (please describe)

**Why A is recommended:** The module prompt says "now is at or after the expiry" means expired, and the locked test `test_an_expired_link_is_refused()` checks that `NOW` equals expiry is expired.

[Answer]: A

---

## Question 2: Claim ID format validation
Should `check_token()` validate that the claim ID matches the pattern `EXP-` followed by digits (like `EXP-0035`)?

**Options:**
- A. Yes, enforce the pattern strictly **[RECOMMENDED]**
- B. No, accept any non-empty string as a claim ID
- C. Other (please describe)

**Why A is recommended:** The docstring says "claim IDs look like EXP-0035" and the locked tests use this format consistently.

[Answer]: A

---

## Question 3: Decision value validation
Should `check_token()` accept only "approve" and "reject" as valid decisions?

**Options:**
- A. Yes, only these two exact values **[RECOMMENDED]**
- B. Accept other values as well
- C. Other (please describe)

**Why A is recommended:** The docstring says "the decision is approve or reject", and `approvals.py` only uses these two values in its `DECISIONS` dictionary.

[Answer]: A

---

## Question 4: Signature comparison error handling
If the token has the right format but a wrong signature, should we return `("invalid", "", "")` or `("invalid", claim_id, decision)`?

**Options:**
- A. Return `("invalid", "", "")` for any invalid token **[RECOMMENDED]**
- B. Return the parsed claim_id and decision even when invalid
- C. Other (please describe)

**Why A is recommended:** The docstring says "For 'invalid', return '' for claim_id and decision." This prevents leaking any information about an invalid token.

[Answer]: A

---

## Question 5: Whitespace and case handling
Should the token parsing handle leading/trailing whitespace, or uppercase letters in the signature?

**Options:**
- A. Strip whitespace from the token, but signatures must be lowercase hex **[RECOMMENDED]**
- B. Accept tokens exactly as given, no trimming
- C. Other (please describe)

**Why A is recommended:** `approvals.py` calls `token.strip()` before passing to `check_token()`, and HMAC hex digests are lowercase by default.

[Answer]: A

---

## Assumptions

1. **HMAC algorithm**: We use HMAC-SHA256 from Python's `hmac` module with `hashlib.sha256`, producing a 64-character hex digest.

2. **Payload format**: The signature is computed over the string `"claim_id.decision.expires_at"` (the first three parts joined by dots), encoded as UTF-8.

3. **Timing-safe comparison**: All signature comparisons use `hmac.compare_digest()` to prevent timing attacks, never `==`.

4. **Transaction boundaries**: `record_decision()` performs the UPDATE but does not call `conn.commit()`; the caller (`approvals.py`) manages the transaction.

5. **Database schema**: The `claims` table has columns `claim_id`, `status`, and `decided_by`. The WHERE clause checks `status = 'manager_review'`.

6. **Row count interpretation**: After the UPDATE, if `cursor.rowcount == 1`, this was the first click (return `True`); if `rowcount == 0`, the claim was already decided or doesn't exist (return `False`).
