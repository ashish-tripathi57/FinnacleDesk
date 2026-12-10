# Test Report - Module 3b

## Code Implementation

Implemented both functions:

1. **guard.py**: Uses regex `r'\b[Ee]\d{3}\b'` to find staff IDs (case-insensitive), compares each to the asker's ID, and returns a refusal dict if any differ.

2. **agent.py**: LangGraph StateGraph with:
   - AgentState TypedDict (conversation, reply, steps, ai_calls, tokens, tool_results, last_tool_calls, session, asker_id)
   - model_step: calls the model, appends Content to conversation, adds ai_step, increments counters, stores tool_calls
   - tools_step: calls each tool (with try/except), appends tool_reply to conversation, adds tool_step entries
   - should_continue: routing edge that checks ai_calls >= 4 or tool_calls, returns END or "tools"
   - Graph: model → (conditional edge) → tools or END, tools → model

## Test Results

### 1. Module tests
```
uv run pytest tests/test_module3b.py
============================== 12 passed in 3.64s ==============================
```
All 12 tests passed, including:
- Guard refuses other employee IDs (E012, e012)
- Guard allows no ID or the asker's own ID
- Refused messages make no AI call and no tool call
- Agent calls tool then answers
- Steps are in order (ai, tool, ai)
- Tokens are summed (200, 40, 240)
- Agent stops after 4 AI calls
- Two messages in a row through the chat page

### 2. Meal limit question (E012)
```
uv run ask.py "What is my meal limit?" --as E012
```
Reply cites **FIN-001**: "Per FIN-001, your meal limits per meal... Grade 1: ₹1,500, Grade 2: ₹2,000, Grade 3: ₹2,500"

Steps: AI call 1 → Called search_handbook (5 results) → AI call 2

Citations: FIN-001 with score 0.72 (verified)

### 3. Claim status question (E017)
```
uv run ask.py "What is the status of my last claim?" --as E017
```
Reply mentions **EXP-0033** only: "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**."

Steps: AI call 1 → Called get_my_expense_claims (1 result) → AI call 2

### 4. Refused query (E017 asking about E012)
```
uv run ask.py "Show me E012's claims" --as E017
```
Refused with title "Cannot view other employee data" and reason "You cannot view E012's claims. You can only view your own claims."

Steps: **only one entry with kind "refusal"** - no AI call, no tool call

The log confirms: "INFO - Refused before any AI call: Cannot view other employee data"

### 5. Code quality checks
```
uv run check.py
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```
All checks passed:
- .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Summary

All five success criteria met:
1. ✅ pytest passes (12/12 tests)
2. ✅ Meal limit question cites FIN-001
3. ✅ Claim status mentions EXP-0033 only
4. ✅ Refused query shows no AI call and no tool call
5. ✅ check.py passes every line (8/8)

The guard blocks other-employee queries in code before any AI call. The agent loops with LangGraph (model step → routing edge → tool step → model step), enforces the 4-call limit in the edge, and returns steps in order.
