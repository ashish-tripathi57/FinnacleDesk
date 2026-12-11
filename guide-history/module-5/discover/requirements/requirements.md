# Module 5: Requirements

## Goal
Implement four functions in `links.py` to create and verify cryptographically signed approval links for manager decisions, ensuring links cannot be forged and only the first decision on a claim is recorded.

## Functional requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates a 64-character lowercase hexadecimal HMAC-SHA256 signature of the payload using the secret key.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected hex output, produces different values for different payloads and keys, and contains only hex characters.

### FR2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC of the first three parts joined by dots.

**Test:** The locked test `test_a_good_link_works()` verifies the token has the right structure (three dots, starts with claim ID) and passes `check_token()` validation.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". A token is invalid if its format is wrong (not matching `EXP-\d+.(approve|reject).\d+.[0-9a-f]{64}`), or if the signature doesn't match the computed HMAC. For invalid tokens, return empty strings for claim_id and decision.

**Test:** The locked tests `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, and `test_a_badly_formed_token_is_refused()` verify that any alteration or wrong format results in "invalid" outcome with empty strings.

### FR4: Check token expiry
`check_token()` returns `("expired", claim_id, decision)` when now is at or after the expiry timestamp. The claim_id and decision are still returned for expired tokens (unlike invalid ones).

**Test:** The locked test `test_an_expired_link_is_refused()` verifies that tokens at or after their expiry return "expired", including the edge case where `now == expires_at`.

### FR5: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to 'manager' only if the claim's current status is 'manager_review'. Returns `True` if a row was updated (first click), `False` otherwise (already decided). The function does not commit; the caller manages the transaction.

**Test:** The locked tests `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify that only the first decision on a waiting claim is recorded, using the UPDATE's row count to determine success.

## Guardrails

### G1: Prevent timing attacks on signatures
**What must never happen:** An attacker cannot learn anything about a valid signature by measuring how long signature comparisons take.

**How code enforces it:** All signature comparisons use `hmac.compare_digest()`, which takes constant time regardless of where strings differ, never the `==` operator.

**Test:** Code review during the execution plan stage will verify that `hmac.compare_digest()` is used in `check_token()`.

### G2: Prevent race conditions in decision recording
**What must never happen:** Two clicks on different links (Approve and Reject) for the same claim at the same moment cannot both succeed.

**How code enforces it:** `record_decision()` uses a single guarded UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`. The database ensures atomicity; only one UPDATE can change the status from 'manager_review', so only one click returns `True`.

**Test:** The locked test `test_a_second_click_changes_nothing()` verifies that the second call to `record_decision()` for the same claim returns `False` and changes nothing.

### G3: Never leak secret key
**What must never happen:** The secret key from `data/approval.key` must never be printed, logged, or committed to version control.

**How code enforces it:** The key is passed as a function parameter but never stored or printed by our functions. `approvals.py` manages the key with file permissions (0o600, owner-only), and `.gitignore` excludes `data/approval.key`.

**Test:** The Finish stage's key check command (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) verifies no keys are staged. Code review verifies no print or log statements reference the key parameter.

### G4: Validate token structure before processing
**What must never happen:** Malformed input must not cause crashes or be processed as if valid.

**How code enforces it:** `check_token()` validates the token format with a regex pattern before attempting signature verification. Claims IDs must match `EXP-\d+`, decisions must be "approve" or "reject", expiry must be digits, and signatures must be exactly 64 hex characters.

**Test:** The locked test `test_a_badly_formed_token_is_refused()` verifies that empty strings, truncated tokens, tokens with wrong decision words, and nonsense input all return "invalid" without crashing.
