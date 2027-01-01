# The agent loop: plan, call tools, repeat until a final answer.
import time

from google.genai import types

import config
import memory
from llm import client
from tools import TOOL_LIST, TOOL_REGISTRY
from logger import get_logger

logger = get_logger()

def run_tool(name, args):
    """Run one tool. Errors become text so the model can react."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        logger.error("Unknown tool requested: %s", name)
        return f"Error: unknown tool '{name}'."
    try:
        return str(func(**(args or {})))
    except TypeError as error:
        logger.error("Bad arguments for %s: %s", name, error)
        return f"Error: wrong arguments for  {name}: {error}"
    except Exception as error:
        logger.error("Tool %s failed: %s", name, error)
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

def transcript(contents):
    """Turn messages into plain text,  for summarizing."""
    lines = []
    for content in contents:
        for part in content.parts or []:
            if part.text:
                who = "User" if content.role == "user" else "Assistant"
                lines.append(f"{who}: {part.text}")
            elif part.function_call:
                lines.append(f"[tool call] {part.function_call.name}")
            elif part.function_response:
                lines.append(f"[tool result] {str(part.function_response.response)[:200]}")
    return "\n".join(lines)

def compact_history(history):
    """When the chat is long, replace old messages with a short summary."""
    if len(history) <= config.SUMMARY_TRIGGER:
        return history

    cut = len(history) - config.KEEP_RECENT
    while cut < len(history) and not is_user_text(history[cut]):
        cut += 1
    if cut <= 0 or cut >= len(history):
        return history

    prompt = (
        "Summarize this conversation in  at most 6 short bullet points."
        "Keep names, decisions, file names and numbers.\n\n" + transcript(history[:cut])
    )
    try:
        response = client.models.generate_content(model=config.MODEL, contents=prompt)
        summary = (response.text or "").strip()
    except Exception:
        return history
    if not summary:
        return history

    intro = types.Content(
        role = "user",
        parts = [types.Part(text="Summary of our earlier conversation:\n" + summary)],
    )
    reply = types.Content(
        role = "model", parts=[types.Part(text="Understood. I will use this ummary.")]
    )
    return [intro, reply] + history[cut:]
    
def make_settings(plan=None):
    """Build the model settings. instructions, known facts, and the plan."""
    instruction = config.SYSTEM_PROMPT
    facts = memory.list_facts()
    if facts: 
        instruction += "\n\nKnown facts about the user (from earlier chats):\n"
        instruction += "\n".join("- " + fact for fact in facts)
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
                logger.warning("Server busy, retring in %ss", wait)
                print(f"    [retry] server busy, waiting {wait}s")
                time.sleep(wait)
            else:
                logger.error("Model call failed: %s", error)
                raise

def run_agent(history, on_step=None):
    """Work on the latest user message. Returns the final answer text.
    on_step is an optional hook we will use on Day 23 for  the web interface.
    """
    user_text = last_user_text(history)
    logger.info("USER: %s", user_text[:200])

    plan = create_plan(user_text)
    if plan:
        print("Plan:")
        print(plan)
        logger.info("PLAN: %s", plan.replace("\n", " | "))
        if on_step:
            on_step({"name": "plan", "args": {}, "result": plan})
    settings = make_settings(plan)

    for step in range(1, config.MAX_STEPS + 1):
        logger.info("STEP %d", step)
        response = call_model(history, settings)
        if not response.candidates or response.candidates[0].content is None:
            logger.error("Model returned no content")
            return "The model returned no answer."

        history.append(response.candidates[0].content)
        calls = response.function_calls

        if not response.function_calls:
            answer = response.text or "(The model returned no text.)"
            logger.info("FINAL: %s", answer[:200].replace("\n", " "))
            return answer

        result_parts = []
        for number, call in enumerate(calls, start=1):
            args = dict(call.args or {})
            print(f"    [step {step}] tool: {call.name} {args}")
            logger.info("TOOL CALL: %s %s", call.name, args)
            if number > config.MAX_CALLS_PER_STEP:
                result = "Error: too many tool calls at once. Use fewer."
            else:
                result = run_tool(call.name, args)
            logger.info("TOOL RESULT: %s", result[:200].replace("\n", " "))
            if on_step:
                on_step({"name": call.name, "args": args, "result": result})
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": result}
                )
            )
        history.append(types.Content(role="user", parts=result_parts))

    message = "Stopped: reached the maximun number of steps."
    logger.warning(message)
    history.append(types.Content(role="model", parts=[types.Part(text=message)]))
    return message

def friendly_error(error):
    """A safe, readable message for the user. The real error goes to the log."""
    logger.error("Request failed: %s", error)
    text = str(error)
    if "429" in text or "RESOURCE_EXHAUSTED" in text:
        return "The free usage limit was reached. Please wait a few minutes and try again."
    if "404" in text:
        return "The AI model is no longer available. The owner needs to update it."
    if "401" in text or "403" in text or "PERMISSION_DENIED" in text:
        return "The API key was rejected. Please check the key."
    if "getaddrinfo" in text or "ConnectError" in text:
        return "No internet connection. Please check your network."
    return "Something went wrong. Please try again."