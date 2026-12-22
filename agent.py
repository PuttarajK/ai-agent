# The agent loop: model asks for tools, my code runs them, repeat
from google.genai import types

import time
import config
from llm import client
from tools import TOOL_LIST, TOOL_REGISTRY

AGENT_SETTINGS = types.GenerateContentConfig(
    system_instruction=config.SYSTEM_PROMPT,
    tools=TOOL_LIST,
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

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

def trim_history(history, limit):
    """Keep recent messages, always starting from a normal user message."""
    history = history[-limit:]
    while history and not is_user_text(history[0]):
        history = history[1:]
    return history


def call_model(history):
    """Call Gemini, retrying a couple of times if the server is busy."""
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model=config.MODEL, contents=history, config=AGENT_SETTINGS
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
    for step in range(1, config.MAX_STEPS + 1):
        response = call_model(history)
        if not response.candidates:
            return "The model returned no answer."

        content = response.candidates[0].content
        history.append(content)

        if not response.function_calls:
            return response.text or "(The model returned no text.)"

        result_parts = []
        for call in response.function_calls:
            print(f"  [step {step}] tool: {call.name} {dict(call.args or {})}")
            result =run_tool(call.name, call.args)
            print("     result:", str(result)[:150])
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": result}
                )
            )
        history.append(types.Content(role="user", parts=result_parts))

    message = "Stopped: reached the maximun number of steps."
    history.append(types.Content(role="model", parts=[types.Part(text=message)]))
    return message
