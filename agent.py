"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the LangGraph nodes."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    last_tool_calls: list
    session: Any
    asker_id: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model. It may return text or ask for tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Build updated state
    conversation = state["conversation"].copy()
    conversation.append(result["content"])
    
    steps = state["steps"].copy()
    steps.append(ai_step(state["ai_calls"] + 1, result))
    
    # Update reply if the model gave text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        "conversation": conversation,
        "reply": reply,
        "steps": steps,
        "ai_calls": state["ai_calls"] + 1,
        "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
        "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
        "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
        "tool_results": state["tool_results"],
        "last_tool_calls": result["tool_calls"],
        "session": state["session"],
        "asker_id": state["asker_id"],
    }


async def tools_step(state: AgentState) -> AgentState:
    """Call each tool the model requested."""
    calls_and_results = []
    tool_results = state["tool_results"].copy()
    steps = state["steps"].copy()
    
    for call in state["last_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
            steps.append(make_tool_step(call.name, result, time.time() - start))
        except Exception as e:
            # Pass the error to the model so it can handle it
            calls_and_results.append((call, e))
            steps.append(make_tool_step(call.name, e, time.time() - start))
    
    # Append the tool reply to the conversation
    conversation = state["conversation"].copy()
    conversation.append(tool_reply(calls_and_results))
    
    return {
        "conversation": conversation,
        "reply": state["reply"],
        "steps": steps,
        "ai_calls": state["ai_calls"],
        "input_tokens": state["input_tokens"],
        "output_tokens": state["output_tokens"],
        "total_tokens": state["total_tokens"],
        "tool_results": tool_results,
        "last_tool_calls": [],  # Clear after processing
        "session": state["session"],
        "asker_id": state["asker_id"],
    }


def should_continue(state: AgentState) -> str:
    """Decide where to go next: to tools, or end."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Continue to tools if the model asked for any
    if len(state["last_tool_calls"]) > 0:
        return "tools"
    
    # Otherwise we're done
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_tool_calls": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
