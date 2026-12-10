# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` function
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement the function to parse the cleaned handbook text using `RULE_ID_PATTERN` and return a list of rule dictionaries.

**Implementation:**
- Use `RULE_ID_PATTERN.finditer()` to find all heading matches with their positions
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract text from end of heading to start of next heading (or EOF)
- Build `full_content = f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

---

### 2. `handbook_search.py` - Add `search()` function
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement vector search using the given helper functions.

**Implementation:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to search
- For each result, build a dict with metadata fields plus computed score
- Score = `max(0.0, min(1.0, 1.0 - distance))`
- Return list of dicts sorted by score descending

---

### 3. `handbook_search.py` - Add `found_rule_ids()` function
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement plain Python filtering to extract and validate rule IDs.

**Implementation:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Filter extracted IDs to keep only those in the valid set
- Preserve order of first appearance (deduplicate while maintaining order)
- Return the filtered list

## Tests to Run

### During Development
1. `uv run pytest tests/test_module2.py -v` - Run after each function is complete
2. `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` - Verify split
3. `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` - Verify search
4. `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` - Verify filtering

### After All Functions Complete
1. `uv run pytest tests/test_module2.py` - All tests must pass
2. `uv run build_index.py` - Build real index, verify "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Verify FIN-001 citation
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Verify no FIN-099 citation
5. `uv run check.py` - Code quality checks

## What We Will NOT Do

- **Not changing the given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()` remain as-is
- **Not changing handler or server:** `handler.py`, `main.py`, and `ui/` files are unchanged
- **Not modifying the locked tests:** `tests/test_module2.py` stays exactly as given
- **Not changing the download or cleaning:** The handbook fetch and markdown cleanup in `build_index.py` are unchanged
- **Not adjusting ChromaDB version:** Keeping `chromadb==1.5.9` as pinned in requirements
- **Not adding UI features:** Source display logic in `ui/` is already built and working
- **Not optimizing embeddings:** Using Gemini's embedding model exactly as given

## Order of Work

1. **First:** Implement `split_into_rules()` and test it in isolation
2. **Second:** Implement `search()` and test with fake index
3. **Third:** Implement `found_rule_ids()` and test the filtering logic
4. **Fourth:** Run full test suite
5. **Fifth:** Build real index and test with CLI commands
6. **Sixth:** Run code quality checks
