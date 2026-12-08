from google import genai
from google.genai import types

import config

client = genai.Client(api_key=config.API_KEY)

def ask_model(history):
    """Send the conversation history to Gemini and return the replay text."""
    response=client.models.generate_content(
        model=config.MODEL,
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=config.SYSTEM_PROMPT,
        ),
    )
    return response.text