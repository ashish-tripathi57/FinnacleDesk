# Module 1 Code Generation Plan

## Steps

### Step 1: Set up timing to measure total duration including retries
- [x] At the very start of `call_gemini()`, capture start time: `start_time = time.time()`
- [x] At the end, calculate duration: `duration = time.time() - start_time`
- [x] This measures the entire function execution, including all retry attempts and exponential backoff waits

### Step 2: Create inner helper function with retry decorator
- [x] Define a nested function inside `call_gemini()`: `def _make_request():`
- [x] Add the retry decorator to this inner function: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This helper will contain the actual API call logic
- [x] The decorator automatically retries on any exception, with waits of ~1s, ~2s between attempts

### Step 3: Create Gemini client and call the API (inside `_make_request()`)
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

### Step 4: Call the helper with exception handling (in outer function)
- [x] Wrap the helper call in try-except: `try: response = _make_request()`
- [x] After tenacity exhausts 3 retries, it re-raises the last exception
- [x] Catch any exception: `except Exception as e:`
- [x] Raise `GeminiAPIError(f"Gemini API call failed after 3 attempts: {e}")`
- [x] `handler.py` turns this into a friendly message for the user

### Step 5: Extract reply text
- [x] Get reply text with `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Returns empty string if no text, as required

### Step 6: Extract and map token counts
- [x] Read from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to dict: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`
- [x] These are the real counts from Gemini, never estimated

### Step 7: Return the result dict
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`
- [x] This structure is what `handler.py` expects and what LangSmith traces

### Step 8: Run unit tests
- [x] Run `uv run pytest tests/test_module1.py` to verify all tests pass with the fake client

