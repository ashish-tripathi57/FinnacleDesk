# Requirement Verification Questions - Module 3b

Please answer each question. Mark your choice and fill in the [Answer] line.

---

## Q1: Staff ID pattern matching

When checking for other employees' staff IDs in the guard, which pattern should match?

A. Only uppercase format (E012, E017) - since the data files use uppercase  
B. Both uppercase and lowercase (E012, e012, E017, e017) - people may type either way  
C. Any case-insensitive letters before digits (employee012, e012, E012)  
D. Other (please describe)

**Recommended: B** - The tests explicitly check both "E012" and "e012", and users will type naturally.

[Answer]:B

---

## Q2: Guard refusal messages

What level of detail should the refusal message include?

A. Generic: "You can only view your own information"  
B. Specific: "You cannot view E012's claims. You can only view your own claims."  
C. Explain the rule: "For privacy, you can only view your own expense claims. Contact Finance for help with other requests."  
D. Other (please describe)

**Recommended: C** - Tells the employee why (privacy) and what to do instead (contact Finance).

[Answer]:B

---

## Q3: Agent loop control

Where should the AI call counter be checked to enforce the 4-call limit?

A. In the model step - check before calling the model  
B. In the edge routing function - decide whether to continue or end  
C. After the model step - stop if the limit is reached  
D. Other (please describe)

**Recommended: B** - The edge decides where to go next. If we've made 4 calls, the edge returns END even if the model wants more tools.

[Answer]:B

---

## Q4: State structure for LangGraph

What should the TypedDict state hold?

A. Only the conversation (list of Content), reply text, and AI call count  
B. Conversation, reply, steps list, AI calls, tokens, tool results  
C. Everything including the session and asker_id  
D. Other (please describe)

**Recommended: B** - The state needs what we return (reply, steps, AI calls, tokens, tool results) and the conversation that grows with each turn.

[Answer]:B

---

## Q5: Tool step error handling

If a tool call fails (raises an exception), what should the agent do?

A. Stop immediately and return an error  
B. Pass the error back to the model in tool_reply() so it can explain or try something else  
C. Retry the tool call up to 3 times  
D. Other (please describe)

**Recommended: B** - The given `tool_step()` already handles exceptions by formatting them as {"kind": "tool", "title": "Called X (failed)", "detail": error message}. Pass the error to the model so it stays in the loop.

[Answer]:B, Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Q6: When to end the agent loop

The agent should end when:

A. The model returns text (no tool calls requested)  
B. The model returns text OR we've made 4 AI calls  
C. The model returns text OR we've made 4 AI calls OR a tool fails  
D. Other (please describe)

**Recommended: B** - The tests expect the agent to stop after 4 AI calls even if the model is still asking for tools. Tool failures should be passed to the model (see Q5).

[Answer]:B, The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model.

---

## Assumptions

1. **Staff ID format**: IDs are the letter E followed by exactly 3 digits (E012, E017). This matches the test data and the patterns in the tests.

2. **Guard runs first**: handler.py already calls guard.refusal_for() before agent.answer(), so the guard never needs to call the agent or touch the MCP session.

3. **LangGraph basics**: The StateGraph has nodes (steps that change state) and edges (functions that only route). State changes in edges are ignored by LangGraph.

4. **Model helpers are complete**: list_tools(), call_model(), call_tool(), tool_reply(), ai_step() and tool_step() in model_tools.py work as documented. We use them as-is.

5. **One message per agent run**: The agent handles one message and returns. Conversation memory across messages is out of scope for this module.

6. **Tool results format**: Each tool result is a dict with "name" (tool name) and "data" (the JSON the tool returned). This matches what _add_citations() expects in handler.py.
