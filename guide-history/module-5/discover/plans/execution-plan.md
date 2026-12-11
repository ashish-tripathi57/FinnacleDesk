# Module 5: Execution plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions that are currently raising `NotImplementedError`:

- `sign(payload, key)` - Create HMAC-SHA256 signature
- `make_token(claim_id, decision, expires_at, key)` - Build the complete token
- `check_token(token, key, now)` - Validate format, signature, and expiry
- `record_decision(conn, claim_id, new_status)` - Atomic database update

## Work order

**Step 1:** Implement `sign(payload, key)`
- Import `hmac` and `hashlib` at the top of the file
- Compute HMAC-SHA256 of payload (UTF-8 encoded) using the key
- Return the digest as a 64-character lowercase hex string

**Step 2:** Implement `make_token(claim_id, decision, expires_at, key)`
- Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign(payload, key)` to get the signature
- Return `f"{payload}.{signature}"`

**Step 3:** Implement `check_token(token, key, now)`
- Import `re` at the top of the file for regex validation
- Use a regex pattern to validate and parse the token format
- If the format is wrong, return `("invalid", "", "")`
- Recompute the signature for the first three parts
- Use `hmac.compare_digest()` to compare signatures securely
- If the signature doesn't match, return `("invalid", "", "")`
- Check if the token is expired (`now >= expires_at`)
- If expired, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

**Step 4:** Implement `record_decision(conn, claim_id, new_status)`
- Execute a single UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- The WHERE clause includes `status = 'manager_review'` to ensure only waiting claims are changed
- Get the cursor's `rowcount` after execution
- Return `True` if `rowcount == 1` (first click), `False` otherwise
- Do not call `conn.commit()`

## Tests to run

1. **Module 5 unit tests:** `uv run pytest tests/test_module5.py -v`
   - Verifies all four functions work correctly in isolation

2. **Full test suite:** `uv run pytest -v`
   - Ensures earlier modules' tests still pass

3. **Approval list command:** `uv run approvals.py list`
   - Shows a waiting claim with Approve and Reject links
   - If no claim is waiting, file RC-10 as E013 first

4. **Decide command:** `uv run approvals.py decide "<approve_link>"`
   - First run should print "Decision recorded: approved"
   - Second run should print "Decision already recorded"

5. **Code quality checks:** `uv run check.py`
   - Runs linting and formatting checks

## What we will NOT do

- Not changing any files other than `links.py`
- Not modifying the locked test file `tests/test_module5.py`
- Not changing `approvals.py`, `approval_pages.py`, or any other given files
- Not adding new features beyond the four required functions
- Not creating any extra test files (the locked tests are comprehensive)
- Not touching the database schema or the `data/approval.key` file
- Not adding logging, print statements, or any debug output to the functions
