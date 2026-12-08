from google.genai import types

import config
from llm import ask_model

# The convesation memory: a list of messages
history = []

print("Chat started. Type 'quit' or 'exit' to stop.")

while True:
    user_input=input("You: ").strip()

    if user_input.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    if not user_input:
        continue

    # Add your message to the memory
    history.append(
        types.Content(role="user",parts=[types.Part(text=user_input)])
    )
    # Keep only the most recent messages
    history = history[-config.MAX_MESSAGES:]

    try:
        # Send the WHOLE history, not just the newest message
        answer=ask_model(history)
        print("AI:", answer)
        history.append(
            types.Content(role="model", parts=[types.Part(text=answer)])
        )

    except Exception as error:
        print("Something went wrong while calling the model.")
        print("Details:", error)
        # Remove your last message so a failed call doesn't leave a broken history
        history.pop()