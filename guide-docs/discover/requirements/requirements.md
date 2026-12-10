# Requirements - Module 3b: Guard and Agent

## Goal

Add a guard that refuses questions about other employees' data before any AI call, and an agent that uses a small loop to decide which tool to call, call it, and answer from the results. The two guardrails are enforced in code: the guard blocks other-employee questions, and the agent stops after 4 AI calls.

## Functional Requirements

### FR1: Guard blocks other-employee queries
The guard checks the message text for staff IDs (E012 or e012) other than the asker's own. If found, it returns a refusal dict with a title and reason. Otherwise it returns None and the message continues to the agent.

**How tested:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID return None.

### FR2: Refused messages make no AI call and no tool call
When the guard refuses a message, handler.py returns the refusal immediately. The agent never runs, so the usage shows 0 AI calls and 0 tool calls.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count stays at 0, and the steps list contains only one entry with kind "refusal".

### FR3: Agent uses LangGraph to loop between model and tools
The agent is a LangGraph StateGraph with two nodes (model step and tool step) and one conditional edge. The model step calls Gemini, which may ask for tools. The edge checks: if the model asked for tools and fewer than 4 AI calls have been made, route to the tool step; otherwise end. The tool step calls each requested tool and routes back to the model.

**How tested:** `test_the_agent_calls_the_tool_then_answers` runs the agent with a fake model that asks for one tool, then answers. The result has ai_calls=2 (once to ask for the tool, once to answer) and the tool result includes the asker's claim data.

### FR4: Agent stops after 4 AI calls
The state counts AI calls. The edge enforces the limit: after the 4th call, the edge routes to END even if the model is still asking for tools. The reply may be empty if the model never gave text.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. The test asserts `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR5: Steps are returned in the order they happened
Each AI call adds an ai_step to the state's steps list. Each tool call adds a tool_step. The returned dict includes the steps in the order the agent ran them: ai, tool, ai, tool, ai.

**How tested:** `test_the_steps_are_in_the_order_they_happened` checks the kinds are `["ai", "tool", "ai"]` for one tool call and answer.

### FR6: Token counts are summed across all AI calls
The state accumulates input_tokens, output_tokens and total_tokens from each call_model(). The final result includes the sums.

**How tested:** `test_the_tokens_are_added_up` checks that after 2 AI calls, the totals are (200, 40, 240).

## Guardrails

### GR1: Other-employee data is blocked in code
The guard uses a regex pattern to find staff IDs (case-insensitive E followed by 3 digits). It compares each found ID to the asker's ID. If any differ, the message is refused before the agent runs. A prompt cannot override this: the check is in Python.

**How enforced:** `guard.refusal_for()` runs before `agent.answer()` in handler.py. If it returns a dict, handler.py returns a refusal response and never calls the agent.

### GR2: AI call limit is enforced in code
The model step increments `state["ai_calls"]` before calling the model. The edge checks `ai_calls >= MAX_AI_CALLS` and routes to END if true. This hard limit cannot be bypassed by the model.

**How enforced:** The edge is a Python function that reads `state["ai_calls"]` and `len(state["last_tool_calls"])`. If `ai_calls >= 4`, it returns END. LangGraph executes this logic; the model has no control over it.

## Out of Scope

- Conversation memory across messages (the full build adds this)
- Asking the user questions when a tool needs more input
- An allow-list of questions that may name other employees (for example managers asking about their team)
- Retrying failed tool calls
- Streaming the reply as it arrives

These features are in the full FinnacleDesk build that your facilitator demonstrates. This module focuses on the guard and the agentic loop.
