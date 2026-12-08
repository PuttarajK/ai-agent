import os
from dotenv import load_dotenv

load_dotenv()

API_KEY=os.getenv("API_KEY")
MODEL="gemini-3.5-flash-lite"
MAX_MESSAGES=20
SYSTEM_PROMPT="You are a helpful assisstant. Answer in simple English, in at most 3 sentences."

if not API_KEY:
    raise SystemExit("API key missing. Check your .env file.")