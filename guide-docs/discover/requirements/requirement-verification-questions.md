# Module 1 - Requirement Verification Questions

## 1. When Gemini returns an empty or missing text response, what should `call_gemini()` return?
A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string  
B. Raise a `GeminiAPIError`  
C. Return `{"reply": "No response available", ...}` with a default message  
D. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, so an empty string is the documented behavior.

[Answer]:A

---

## 2. Should the retry logic apply to all exceptions from Gemini, or only specific ones?
A. Retry all exceptions (network errors, API errors, timeouts)  
B. Only retry transient errors (503, rate limits, timeouts) and let others fail immediately  
C. Only retry the specific errors tested in the test file  
D. Other (please describe)

**Recommended:** A  
**Reason:** The tests use a generic `RuntimeError`, and the task says "retry when Gemini is busy". Retrying all exceptions is simpler and handles network issues too.

[Answer]:A, Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## 3. How should the duration be measured?
A. Total time including all retry attempts and wait periods  
B. Only the time spent in successful API calls, excluding waits  
C. Time of the last (successful) attempt only  
D. Other (please describe)

**Recommended:** A  
**Reason:** From a user perspective, duration means total time they waited. This includes retries and exponential backoff waits.

[Answer]:A

---

## 4. What should happen if the response has no `usage_metadata` field?
A. Return zeros for all token counts: `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`  
B. Raise a `GeminiAPIError` because we can't track cost  
C. Use None for the token counts  
D. Other (please describe)

**Recommended:** B  
**Reason:** The requirement says "never estimate or invent" token counts. If Gemini doesn't provide them, we can't return accurate cost data to LangSmith.

[Answer]:A, Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names.

## 5. Should each retry be logged? 
Suggested answer: "No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings."

---

## Assumptions

1. **Library versions in `pyproject.toml` are correct**: The given versions (`google-genai`, `tenacity`, `langsmith`) are tested and work together.

2. **The `@traceable` decorator automatically reads `usage_metadata` from the returned dict**: The decorator is already configured with the right metadata keys, so we just need to return the dict with the correct structure.

3. **The model name `gemini-3.5-flash-lite` exists and is accessible**: The given `MODEL_NAME` is valid for the Gemini API.

4. **Exponential backoff parameters (`multiplier=1, min=1, max=4`) match tenacity's expected format**: These values will produce waits of approximately 1s, 2s, 4s across three attempts.

5. **The GEMINI_API_KEY in `.env` is valid**: The key is already set up and authorized to call the Gemini API.

