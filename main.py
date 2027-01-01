# Chat loop that uses the agent
from google.genai import types

import config
import memory
from agent import compact_history, friendly_error, run_agent, trim_history

def choose_session():
    """Ask whether to continue the last chat. Returns (session_id, history)."""
    sessions = memory.list_sessions()
    if sessions:
        latest = sessions[0]
        answer = input(f"Continue your last chat '{latest['title']}'? (y/n):").strip().lower()
        if answer == "y":
            saved = memory.load_messages(latest["id"], limit=config.MAX_MESSAGES)
            return latest["id"], trim_history(saved, config.MAX_MESSAGES)
    return memory.create_session("New chat"), []

session_id, history = choose_session()
title_is_set = len(history) > 0

print("Agent started. Type 'quit' or 'exit' to stop.")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    if not user_input:
        continue

    if len(user_input) > config.MAX_INPUT_CHARS:
        print(f"Message too long (limit {config.MAX_INPUT_CHARS} characters).")
        continue

    if not title_is_set:
        memory.rename_session(session_id, user_input[:40])
        title_is_set = True

    history = compact_history(history)
    checkpoint = len(history)
    history.append(types.Content(role="user", parts=[types.Part(text=user_input)]))

    try:
        answer = run_agent(history)
        print("AI: ", answer)
        for content in history[checkpoint:]:
            memory.save_message(session_id, content)
    except Exception as error:
        print("AI: ", friendly_error(error))
        del history[checkpoint:]

    history = trim_history(history, config.MAX_MESSAGES)