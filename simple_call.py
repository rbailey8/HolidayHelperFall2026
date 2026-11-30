"""The simplest possible Gemini call: send one message, print the reply.

Run it:  python3 simple_call.py
"""

import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # loads GEMINI_API_KEY (and optional GEMINI_MODEL) from .env

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

response = client.models.generate_content(
    model=model,
    contents="Say hello in one short sentence.",
)

print(response.text)
