# Code Generation Plan - Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex matching
- [x] Define the regex pattern for staff IDs: `r'\b[Ee]\d{3}\b'` (matches E012, e012, etc.)
- [x] In `refusal_for(text, asker_id)`:
  - Find all staff IDs in the text using `re.findall()`
  - Normalize to uppercase for comparison
  - Check if any found ID differs from the asker's ID (also normalized)
  - If a different ID is found, return `{"title": "Cannot view other employee data", "reason": "You cannot view E012's claims. You can only view your own claims."}` (using the actual ID found)
  - Otherwise return `None`

## Step 2: Implement agent.py - State definition
- [x] Import required types from `google.genai.types`, `langgraph.graph`, `typing`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` as a `TypedDict` with:
  - `conversation`: list (the Content objects)
  - `reply`: str (the final answer text)
  - `steps`: list (the "What I did" entries)
  - `ai_calls`: int (count of AI calls made)
  - `input_tokens`: int (sum across calls)
  - `output_tokens`: int (sum across calls)
  - `total_tokens`: int (sum across calls)
  - `tool_results`: list ({"name": ..., "data": ...} for each tool call)
  - `last_tool_calls`: list (the tool calls from the most recent model response)
  - `session`: Any (the MCP session, passed through)
  - `asker_id`: str (passed through)

## Step 3: Implement agent.py - Model step
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Get the tools from the session: `tools = await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append the model's Content to the conversation: `conversation.append(result["content"])`
- [x] Add the AI step to steps: `steps.append(ai_step(ai_calls + 1, result))`
- [x] Increment ai_calls and accumulate tokens
- [x] Store the tool calls in last_tool_calls: `result["tool_calls"]`
- [x] If the result has text, store it in reply
- [x] Return the updated state dict

## Step 4: Implement agent.py - Tool step
- [x] Define `async def tool_step(state: AgentState) -> AgentState:`
- [x] For each tool call in `state["last_tool_calls"]`:
  - Call the tool: `call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Wrap in try/except to catch exceptions
  - Add a tool_step to steps
  - Add {"name": call.name, "data": result} to tool_results
- [x] Build the tool reply message: `tool_reply(list of (call, result) tuples)`
- [x] Append the tool reply to the conversation
- [x] Clear last_tool_calls (set to empty list)
- [x] Return the updated state dict

## Step 5: Implement agent.py - Routing edge
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return END
- [x] Check if `len(state["last_tool_calls"]) > 0`: return "tools"
- [x] Otherwise return END

## Step 6: Implement agent.py - Build and run the graph
- [x] In `answer(session, text, asker_id)`:
  - Create the initial state dict with the user's message in the conversation
  - Create a `StateGraph(AgentState)`
  - Add node "model" with model_step
  - Add node "tools" with tool_step
  - Set "model" as the entry point
  - Add conditional edge from "model" using should_continue, mapping "tools" to "tools" and END to END
  - Add edge from "tools" to "model"
  - Compile the graph
  - Invoke the graph with the initial state
  - Extract and return the required fields: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 7: Verify imports and type annotations
- [x] Check that all imports are present and correct
- [x] Check that the state updates in steps return dict (not partial updates)
- [x] Check that END is imported from langgraph.graph

## Verification After Code

After writing the code, I will:
1. Run `uv run pytest tests/test_module3b.py` and check all tests pass
2. Run the 4 ask.py commands from the success criteria
3. Run `uv run check.py` and verify all lines pass
4. Write a test report quoting the real output
