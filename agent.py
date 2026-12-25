# The agent loop: plan, call tools, repeat until a final answer.
import time

from google.genai import types

import config
from llm import client
from tools import TOOL_LIST, TOOL_REGISTRY

def run_tool(name, args):
    """Run one tool. Errors become text so the model can react."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return f"Error: unknown tool '{name}'."
    try:
        return str(func(**(args or {})))
    except TypeError as error:
        return f"Error: wrong arguments for  {name}: {error}"
    except Exception as error:
        return f"Error: {name} failed: {error}"

def is_user_text(content):
    """True for a normal user message (not a tool result)."""
    return bool(content.role == "user" and content.parts and content.parts[0].text)

def last_user_text(history):
    """Text of the most recent normal user message."""
    for content in reversed(history):
        if is_user_text(content):
            return content.parts[0].text
    return ""

def trim_history(history, limit):
    """Keep recent messages, always starting from a normal user message."""
    history = history[-limit:]
    while history and not is_user_text(history[0]):
        history = history[1:]
    return history

def make_settings(plan=None):
    """Build the model settings. A plan, if any, is added to the instructions."""
    instruction = config.SYSTEM_PROMPT
    if plan:
        instruction += (
            "\n\nPlan for this request (follow it, but adjust if a tool fails):\n" + plan
        )
    return types.GenerateContentConfig(
        system_instruction=instruction,
        tools=TOOL_LIST,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

def create_plan(user_text):
    """Ask the model for a short plan. Returns  None when no plan is needed."""
    if not config.PLANNING:
        return None
    prompt = (
        f"Available tools: {','.join(TOOL_REGISTRY)}.\n"
        "If this request can be answered directly without tools, reply with exactly: No PLAN\n"
        "Otherwise write a numbered plan of at most 5 short steps, naming the tool "
        f"Request: {user_text}"
    )
    try:
        response = client.models.generate_content(model = config.MODEL, contents=prompt)
        text = (response.text or "").strip()
    except Exception:
        return None
    if not text or text.upper().startswith("NO PLAN"):
        return None
    return text

def run_tool(name, args):
    """Run one tool. Errors become text so the model can react."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return f"Error: unknown tool '{name}'."
    try:
        return str(func(**(args or {})))
    except TypeError as error:
        return f"Error: wrong arguments for {name}: {error}"
    except Exception as error:
        return f"Error: {name} failed: {error}"

def call_model(history, settings):
    """Call Gemini, retrying a couple of times if the server is busy."""
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model=config.MODEL, contents=history, config=settings
            )
        except Exception as error:
            busy = "429" in str(error) or "503" in str(error)
            if busy and attempt < 2:
                wait = 5 * (attempt + 1)
                print(f"    [retry] server busy, waiting {wait}s")
                time.sleep(wait)
            else:
                raise

def run_agent(history):
    """Work on the latest user message. Returns the final answer text."""
    plan = create_plan(last_user_text(history))
    if plan:
        print("Plan:")
        print(plan)
    settings = make_settings(plan)

    for step in range(1, config.MAX_STEPS + 1):
        response = call_model(history, settings)
        if not response.candidates or response.candidates[0].content is None:
            return "The model returned no answer."

        history.append(response.candidates[0].content)

        if not response.function_calls:
            return response.text or "(The model returned no text.)"

        result_parts = []
        for call in response.function_calls:
            args = dict(call.args or {})
            print(f"  [step {step}] tool: {call.name} {args}")
            result =run_tool(call.name, args)
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": result}
                )
            )
        history.append(types.Content(role="user", parts=result_parts))

    message = "Stopped: reached the maximun number of steps."
    history.append(types.Content(role="model", parts=[types.Part(text=message)]))
    return message
