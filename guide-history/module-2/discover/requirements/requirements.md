# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Enable the Finance help desk to answer questions from the company handbook instead of from Gemini's memory. Every answer must be traceable to handbook rules, and only rules that the search actually found can appear as sources. This prevents the AI from citing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** The handbook text is split into 12 passages, one per rule, each identified by its rule ID (e.g., FIN-001), title, and text content.

**How:** `split_into_rules(text)` in `build_index.py` uses the given `RULE_ID_PATTERN` to find headings like `### **FIN-001 Meals**`. Each rule's text runs from after its heading to the start of the next heading (or end of file). Each passage returns: `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are found with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", contains "2,500", and doesn't swallow FIN-003's text.

---

### FR2: Find the most relevant handbook passages for a question
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by similarity score from 0 (unrelated) to 1 (identical meaning).

**How:** `search(question)` in `handbook_search.py` calls `embed_question()` to convert the question to a vector, then queries the Chroma collection (opened by `open_collection()`) for the closest passages using cosine distance. Score = 1 - distance, clamped to [0, 1]. Each result includes `rule_id`, `title`, `text`, `source`, and `score`.

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder pointing at FIN-003 and checks it ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies descending score order, range [0, 1], and all required fields present.

---

### FR3: Show only rule IDs that the search actually found
**What:** The desk's citations list includes only rule IDs that (1) the AI reply mentions AND (2) the search returned. Made-up IDs like FIN-099 never appear as sources.

**How:** `found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs from the reply using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`), filters to keep only IDs present in the passages list, and returns them in the order of first mention in the reply. No AI call, plain Python only.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives passages with FIN-001 and FIN-003, reply mentions "FIN-099 and FIN-001", and checks only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler flow and verifies FIN-099 doesn't appear in citations.

## Guardrails

### G1: No rule text leakage between passages
**Risk:** If `split_into_rules()` doesn't stop at the next heading, one rule's passage could include another rule's text, causing wrong citations.

**Enforcement:** Each rule's text ends when the next `RULE_ID_PATTERN` match is found. The test checks FIN-001 doesn't contain "FIN-003".

### G2: Score range must stay [0, 1]
**Risk:** If Chroma returns unexpected distance values, unclamped scores could break the confidence calculation or display.

**Enforcement:** Score = max(0.0, min(1.0, 1 - distance)). The test asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show a rule the search didn't find
**Risk:** If `found_rule_ids()` doesn't filter against the passages list, made-up rule IDs from the AI appear as authoritative sources.

**Enforcement:** The function only returns IDs where `rule_id in {p["rule_id"] for p in passages}`. The test specifically checks FIN-099 is excluded when not in the search results.

### G4: API keys stay in `.env`
**Risk:** Accidentally committing keys to version control.

**Enforcement:** Never read, print, or search `.env`. Check staged files only before commit: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`.

**Test:** Manual check at Finish stage; no keys in source code.

## Success Criteria

1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, with only real rule IDs in citations.
4. `uv run check.py` passes every line (code quality).
5. The key check on staged files finds nothing.
