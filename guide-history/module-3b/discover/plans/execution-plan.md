# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Add the refusal check
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find staff IDs in the text (case-insensitive E followed by 3 digits)
- Compare each found ID to the asker_id (case-insensitive)
- If any ID differs from the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py` - Build the LangGraph agent
Fill in `answer(session, text, asker_id)`:
- Define a `TypedDict` for the state: conversation (list of Content), reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, last_tool_calls
- Write the model step: list tools, call the model with the conversation, append the model's Content to the conversation, add an ai_step, increment ai_calls, accumulate tokens, store tool_calls in last_tool_calls, update reply if the model gave text
- Write the tool step: call each tool from last_tool_calls, collect results, append tool_reply() to the conversation, add a tool_step for each call, record tool_results as {"name": ..., "data": ...}
- Write the routing edge: if last_tool_calls is not empty and ai_calls < MAX_AI_CALLS, go to "tools"; otherwise go to END
- Build the StateGraph: add the two nodes, set "model" as the entry point, add the conditional edge from "model", add an unconditional edge from "tools" back to "model"
- Compile and invoke the graph, return the final state with the required keys

## Tests to Run

1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI call or tool call
5. `uv run check.py` - all checks must pass

## What We Will Not Do

- **Conversation memory**: Not storing history across messages (out of scope)
- **Questions back to the user**: Not asking the user for missing tool inputs (out of scope)
- **Allow-list**: Not building a YAML list of questions that may name other employees (out of scope)
- **Retry logic**: Not retrying failed tool calls (errors are passed to the model)
- **Streaming**: Not streaming the reply as it arrives (out of scope)
- **Extra test files**: Not adding custom tests (the locked tests are sufficient for this module)

## Work Estimate

This is one deliverable: two functions in two files. The guard is straightforward (regex and comparison). The agent needs LangGraph setup (state, nodes, edges, graph compilation) but the helper functions in model_tools.py handle the actual AI and tool calls.
