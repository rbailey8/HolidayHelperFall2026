"""A simple Gemini chat that remembers each user's conversation.

Run it:  python3 simple_chat_history.py   (type "quit" to stop)
"""

import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # loads GEMINI_API_KEY from .env
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Load everyone's saved chats (or start fresh)
all_history = {}
if os.path.exists("simple_history.json"):
    all_history = json.load(open("simple_history.json"))

user = input("Your name: ")
history = all_history.get(user, [])

while True:
    message = input("You: ")
    if message == "quit":
        break

    # Add the message, then send the WHOLE history so Gemini remembers
    history.append({"role": "user", "parts": [{"text": message}]})
    response = client.models.generate_content(model=model, contents=history)
    history.append({"role": "model", "parts": [{"text": response.text}]})
    print("AI:", response.text)

    # Save after every reply
    all_history[user] = history
    json.dump(all_history, open("simple_history.json", "w"), indent=2)
