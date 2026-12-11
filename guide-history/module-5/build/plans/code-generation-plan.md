# Module 5: Code generation plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest as a string using `.hexdigest()`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Define regex pattern: `r"^(EXP-\d+)\.(approve|reject)\.(\d+)\.([0-9a-f]{64})$"`
- [x] Match the token against the pattern
- [x] If no match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expires_at_str, and provided_signature from the match groups
- [x] Convert expires_at_str to an integer
- [x] Check if expired: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Recompute the expected signature: `expected = sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If everything is valid, return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `rowcount == 1`

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` - verify all tests pass
- [x] Run `uv run pytest` - verify all earlier tests still pass
- [x] Run `uv run approvals.py list` - verify a waiting claim appears with links
- [x] Run `uv run approvals.py decide "<approve_link>"` - verify first run says "recorded"
- [x] Run the same decide command again - verify second run says "already recorded"
- [x] Run `uv run check.py` - verify all checks pass
