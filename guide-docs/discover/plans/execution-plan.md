# Module 1 Execution Plan

## Files to change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
Add approximately 30 lines of code inside the `call_gemini()` function:
- Create a Gemini client with the API key from environment
- Wrap the API call with tenacity's `@retry` decorator for automatic retry logic
- Call `client.models.generate_content()` with model, contents, and config
- Extract the reply text from the response
- Extract token counts from `usage_metadata` and map field names
- Measure total duration with `time.time()`
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If retries exhausted, raise `GeminiAPIError`

The `@traceable` decorator line, imports, `MODEL_NAME`, and `GeminiAPIError` class stay unchanged.

## Tests to run

### During development
1. `uv run pytest tests/test_module1.py -v` - run all unit tests with the fake Gemini client

### After code complete
1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - real call shows reply and token counts
3. `uv run check.py` - all 7 checks pass

## What I will NOT do

- Change any other file (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`)
- Change the `@traceable` line, imports, or `MODEL_NAME` in `gemini_client.py`
- Add logging that prints the API key
- Add extra features beyond the requirements (such as caching, streaming, or conversation history)

