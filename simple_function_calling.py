"""A simple Gemini chat with history AND function calling (a wish list).

Try: "Add a red scarf to my wish list", "Remove the scarf", "What's on my list?"
Run it:  python3 simple_function_calling.py   (type "quit" to stop)
"""

import json
import logging
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # loads GEMINI_API_KEY from .env
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
logging.getLogger("google_genai.models").setLevel(logging.ERROR)  # hide a harmless warning

# Load everyone's saved chats and wish lists (or start fresh)
all_history, wishlists = {}, {}
if os.path.exists("simple_history.json"):
    all_history = json.load(open("simple_history.json"))
if os.path.exists("simple_wishlists.json"):
    wishlists = json.load(open("simple_wishlists.json"))

user = input("Your name: ")
history = all_history.get(user, [])
wishlist = wishlists.setdefault(user, [])


# The tools. Gemini reads the name + docstring to decide when to call each one.
def add_to_wishlist(item: str) -> str:
    """Add an item to the user's wish list."""
    wishlist.append(item)
    print(f"  [tool] added {item}")
    return f"Wish list is now: {wishlist}"


def remove_from_wishlist(item: str) -> str:
    """Remove an item from the user's wish list. Use the exact name from the list."""
    if item in wishlist:
        wishlist.remove(item)
        print(f"  [tool] removed {item}")
    return f"Wish list is now: {wishlist}"


def show_wishlist() -> str:
    """Show everything on the user's wish list."""
    print("  [tool] checked the list")
    return f"Wish list: {wishlist}"


# Passing Python functions as tools = the library calls them for us automatically
config = types.GenerateContentConfig(
    tools=[add_to_wishlist, remove_from_wishlist, show_wishlist],
)

while True:
    message = input("You: ")
    if message == "quit":
        break

    history.append({"role": "user", "parts": [{"text": message}]})
    response = client.models.generate_content(model=model, contents=history, config=config)
    history.append({"role": "model", "parts": [{"text": response.text}]})
    print("AI:", response.text)

    # Save both files after every reply
    all_history[user] = history
    json.dump(all_history, open("simple_history.json", "w"), indent=2)
    json.dump(wishlists, open("simple_wishlists.json", "w"), indent=2)
