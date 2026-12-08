from google import genai
from google.genai import types

import config
from tools import get_time

client=genai.Client(api_key=config.API_KEY)

response = client.models.generate_content(
    model=config.MODEL,
    contents="What time is it right now?",
    config=types.GenerateContentConfig(
        tools=[get_time],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    ),
)

if response.function_calls:
    for call in response.function_calls:
        print("Model wants to call:",call.name)
        print("With arguments:",call.args)
    else:
        print("No tool requested. Text reply:", response.text)

        """jvygbcbhbh"""