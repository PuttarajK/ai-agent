from google import genai
from google.genai import types

import config

client = genai.Client(api_key=config.API_KEY)
