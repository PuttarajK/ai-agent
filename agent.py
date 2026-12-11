# The agent loop: model asks for tools, my code runs them, repeat
from google.genai import types

import config
from llm import client
from tools import TOOL_LIST, TOOL_REGISTRY

AGENT_SETTINGS = types.GenerateContentConfig(
    system_instruction=config.SYSTEM_PROMPT,
    tools=TOOL_LIST,
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

def run_tool(name, args):
    """Run one tool and return its result as text."""
    return str(TOOL_REGISTRY[name](**(args or {})))

def trim_history(history, limit):
    """Keep recent messages, starting from a plain user message."""
    if len(history) <= limit:
        return history
    hidtory = history[-limit:]
    while history and not (
        history[0].role == "user" and history[0].parts and history[0].parts[0].text
    ):
        history = history[1:]
    return history

def run_agent(history):
    """Work on the latest user message. Returns the final answer text."""
    for step in range(1, config.MAX_STEPS + 1):
        response = client.models.generate_content(
            model=config.MODEL, contents=history, config=AGENT_SETTINGS
        )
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
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": result}
                )
            )
        history.append(types.Content(role="user", parts=result_parts))

    message = "Stopped: reached the maximun number of steps."
    history.append(types.Content(role="model", parts=[types.Part(text=message)]))
    return message
