# Chat llop that uses the agent
from google.genai import types

import config
from agent import run_agent, trim_history

history = []

print("Agent started. Type 'quit' or 'exit' to stop.")

while True:
    user_input=input("You: ").strip()

    if user_input.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    if not user_input:
        continue

    checkpoint = len(history)
    history.append(types.Content(role="user", parts=[types.Part(text=user_input)]))
    
    try:
        answer = run_agent(history)
        print("AI:", answer)
    except Exception as error:
        print("Something went wrong while running the agent.")
        print("Details:", error)
        # Delete last message 
        del history[checkpoint:]

    history = trim_history(history, config.MAX_MESSAGES)