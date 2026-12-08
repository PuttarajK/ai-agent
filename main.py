import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load the API key from the .env file
load_dotenv()
API_KEY=os.getenv("API_KEY")

# 2. The model name (change it here if needed)
MODEL="gemini-3.5-flash-lite"

# keep only the last 20 messages
MAX_MESSAGES=20

# 3. Stop early if the key is missing
if not API_KEY:
    raise SystemExit("API key missing. Check your .env file.")

# 4. Create the client (the connection to Gemini)
client=genai.Client(api_key=API_KEY)

# 5. Send one question and print the answer

SYSTEM_PROMPT="You are a helpful assisstant. Answer in simple English, in at most 3 sentences."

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
    history = history[-MAX_MESSAGES:]

    try:
        # Send the WHOLE history, not just the newest message
        response=client.models.generate_content(
            model=MODEL,
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )
        answer=response.text
        print("AI:",answer)

        # Add the model's answer to the memory too
        history.append(
            types.Content(role="model", parts=[types.Part(text=answer)])
        )

    except Exception as error:
        print("Something went wrong while calling the model.")
        print("Details:", error)

        # Remove your last message so a failed call doesn't leave a broken history
        history.pop()