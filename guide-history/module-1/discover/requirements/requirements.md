# Module 1 Requirements: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can send employee questions to Google's Gemini AI model and display reliable answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
`call_gemini()` must create a Gemini client with the API key from the environment variable `GEMINI_API_KEY`, then call `client.models.generate_content()` passing:
- `model=MODEL_NAME` (the given constant `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are passed correctly.

### FR2: Return the reply text
Extract the text from Gemini's response and return it in a dict under the key `"reply"`. If the response has no text or the text is empty, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply text matches what Gemini returned.

### FR3: Return real token counts, never estimated
Read the token counts from the response's `usage_metadata` field (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and return them in the dict under `"usage_metadata"` as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`. These numbers drive LangSmith's cost tracking, so they must come from Gemini, not from estimates.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned counts match the response's `usage_metadata` exactly.

### FR4: Return call duration
Measure the total time spent in `call_gemini()`, including all retry attempts and wait periods, and return it in seconds (as a number) under the key `"duration"`.

**Test:** `test_it_reports_how_long_the_call_took` verifies that duration is a non-negative number.

### FR5: Retry on failure
If the API call raises any exception, wait 1 second and try again. If the second attempt also fails, wait 2 seconds and try a third time. After 3 failed attempts in all, raise `GeminiAPIError` with a short message describing the failure. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt. `test_it_gives_up_after_three_attempts` checks that after 3 failures a `GeminiAPIError` is raised.

## Guardrails

### GR1: The API key stays in `.env`
The key is loaded from the environment with `os.getenv("GEMINI_API_KEY")`. The code must never print, log, or write the key into any file.

**Enforcement:** Code reads the key only through `os.getenv()` and passes it directly to the client constructor. No logging or print statements include the key.

**Test:** Manual check with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit, which must find nothing.

### GR2: Keep given code unchanged
The `@traceable` decorator line, the imports, `MODEL_NAME`, and `GeminiAPIError` in `gemini_client.py` are given. The locked test file `tests/test_module1.py` and all other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) must not be changed.

**Enforcement:** Only the body of `call_gemini()` is written; no other lines in `gemini_client.py` or any other file are modified.

**Test:** Manual review that only `call_gemini()` body has changed.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module1.py` passes all tests (the live test is skipped by default)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts above zero in the usage section
3. `uv run check.py` passes every check

