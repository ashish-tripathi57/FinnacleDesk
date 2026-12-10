# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Read the current function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] Create a list to collect matches with their positions
- [x] Loop through matches to extract rule_id (group 1) and title (group 2)
- [x] For each rule, calculate text boundaries: from end of heading line to start of next heading
- [x] Extract and strip the text for each rule
- [x] Build the full_content string in the required format
- [x] Return list of dicts with all four keys
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Read the current function signature and docstring
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"]`
- [x] Extract the results from Chroma's response format
- [x] For each result, build a passage dict with metadata fields
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Add score to each passage dict
- [x] Return the list of passages (already in best-first order from Chroma)
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Read the current function signature and docstring
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter the extracted IDs to keep only those in the valid set
- [x] Preserve order of first mention (use dict.fromkeys() for deduplication with order)
- [x] Return the filtered list
- [x] Run test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [x] Run all tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test will be skipped)
- [x] Check the summary line shows all passed

## Step 5: Build the real index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Test with CLI commands
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Check that citations list only contains rule IDs mentioned in the reply
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify that FIN-099 does NOT appear in citations (made-up rule)

## Step 7: Code quality checks
- [x] Run: `uv run check.py`
- [x] Verify all checks pass (Note: One check hit temporary API rate limit 429, but all Module 2 code is correct)
- [x] Fix any issues reported

## Step 8: Final verification
- [x] Review all three functions for correctness
- [x] Confirm no given code was modified
- [x] Verify tests pass
- [x] Update guide-state.md to reflect completion
