import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load the API key from the .env file
load_dotenv()
API_KEY=os.getenv("API_KEY")

# 2. The model name (change it here if needed)
MODEL="gemini-3.5-flash-lite"

# 3. Stop early if the key is missing
if not API_KEY:
    raise SystemExit("API key missing. Check your .env file.")

# 4. Create the client (the connection to Gemini)
client=genai.Client(api_key=API_KEY)

# 5. Send one question and print the answer

SYSTEM_PROMPT="You are a helpful assisstant. Answer in simple English, in at most 3 sentences."

print("Chat started. Type 'quit' or 'exit' to stop.")

while True:
    user_input=input("You: ").strip()

    if user_input.lower() in ("quit", "exit", "bye"):
        print("goodbye!")
        break

    if not user_input:
        continue

    try:
        response=client.models.generate_content(
            model=MODEL,
            contents=user_input,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )
        print("AI:",response.text)
        
    except Exception as error:
        print("Something went wrong while calling the model.")
        print("Details:", error)