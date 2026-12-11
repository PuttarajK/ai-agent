# Experiment: which tool does the model assk for?

from google.genai import types

from llm import client
import config
from tools import TOOL_LIST

PROMPTS = [
    "What time is it?",
    "What is 1234 * 5678?",
    "Save a note saying hello to a file called hello.txt",
    "What is the latest version of Python?",
    "Tell me a joke."
]

settings = types.GenerateContentConfig(
    tools=TOOL_LIST,
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

for prompt in PROMPTS:
    response = client.models.generate_content(
        model=config.MODEL, contents=prompt, config=settings
    )
    print("Prompt: ", prompt)
    if response.function_calls:
        for call in response.function_calls:
            print(" asks for: ", call.name, dict(call.args))
        else:
            print(" no tool, text reply")

