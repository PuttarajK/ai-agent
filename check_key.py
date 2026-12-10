import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("API_KEY")

if key:
    print("key loaded")
else:
    print("key missing - check your .env file")

    