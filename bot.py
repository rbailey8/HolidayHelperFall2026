"""Holiday Helper core: the theme, saved chats, and the Gemini request.

app.py (the web server) imports this file. You can also run it directly
for a plain terminal chat:  python bot.py

What this file teaches:
  1. Making an API request to Gemini
  2. A system instruction (the bot's theme)
  3. Memory: we resend the history on every turn
  4. Saving chats to a JSON file, keyed by username

BONUS (end of the workshop): bonus_tools.py adds function calling, so Holiday Helper
can save gifts to a list. Set USE_TOOLS = True below to turn it on.
"""

import json
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

import bonus_tools  # our own file: the BONUS gift-list tools

load_dotenv()  # reads GEMINI_API_KEY (and optional GEMINI_MODEL) from .env

# ---------------------------------------------------------------- settings
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")  # change in .env if needed
CHATS_FILE = "chats.json"   # { "alice": [ {"role": "user", "content": "..."}, ... ] }
MAX_HISTORY = 30            # only send the last N messages (saved file keeps all)

# BONUS: after you've read bonus_tools.py, change this to True and restart.
USE_TOOLS = False

# TODO (students): change the name, personality, and rules!
THEME = """You are Holiday Helper, a friendly personal shopping assistant for holiday gifts.
Start by asking about the person they're shopping for: interests, personality, and what they
already have. Ask for the budget early. Ask one or two questions at a time, never a long list.
Then suggest 3 gift ideas that fit the budget. For each, give the gift, a rough price, and one
sentence on why it suits that person. Also offer one cheaper or DIY alternative.
Never go over the budget. Prices are estimates from general knowledge: say so, and never claim
you checked live prices or deals.
End with a follow-up question that narrows things down. Keep replies under 150 words."""

# ------------------------------------------------------- connect to Gemini
if not os.getenv("GEMINI_API_KEY"):
    sys.exit("No API key found. Copy .env.example to .env and paste your key "
             "from https://aistudio.google.com/apikey")

client = genai.Client(  # finds GEMINI_API_KEY in the environment
    http_options=types.HttpOptions(timeout=30_000),  # give up after 30 seconds
)


# ------------------------------------------------------------ JSON storage
def load_json(path: str) -> dict:
    """Return the file's contents, or an empty dict on first run."""
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: dict) -> None:
    """Write data to the file, replacing what was there."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_history(user: str) -> list[dict]:
    """All saved messages for one user (a list, empty if they're new)."""
    return load_json(CHATS_FILE).get(user, [])


def save_history(user: str, history: list[dict]) -> None:
    """Save one user's messages without touching anyone else's."""
    chats = load_json(CHATS_FILE)
    chats[user] = history
    save_json(CHATS_FILE, chats)


def get_gifts(user: str) -> dict:
    """The user's gift list. Always empty unless the bonus (USE_TOOLS) is on."""
    if not USE_TOOLS:
        return {"items": [], "total": 0}
    return bonus_tools.get_gifts(user)


# ------------------------------------------------------------- the AI call
def to_contents(history: list[dict]) -> list[types.Content]:
    """Turn our saved messages into the format the API expects."""
    return [
        types.Content(role=m["role"], parts=[types.Part(text=m["content"])])
        for m in history
    ]


def ask_bot(history: list[dict], user: str) -> str:
    """Send the conversation to Gemini and return the reply text.

    The API is STATELESS: it remembers nothing between calls. The only
    reason Holiday Helper "remembers" is that we send the history every time.
    """
    config = types.GenerateContentConfig(system_instruction=THEME)

    if USE_TOOLS:  # BONUS: also give Gemini the gift-list tools
        config = types.GenerateContentConfig(
            system_instruction=THEME + bonus_tools.TOOL_RULES,
            tools=bonus_tools.make_tools(user),
        )

    response = client.models.generate_content(
        model=MODEL,
        contents=to_contents(history[-MAX_HISTORY:]),
        config=config,
    )
    return response.text or "I couldn't come up with a reply. Try asking another way."


# ---------------------------------------------- terminal version (optional)
def main() -> None:
    user = input("Username: ").strip().lower() or "guest"
    history = get_history(user)
    print(f"\nHi {user}! Chat with Holiday Helper (type 'quit' to exit).")
    if history:
        print(f"(Loaded {len(history)} saved messages.)")

    while True:
        text = input("\nYou: ").strip()
        if text.lower() in ("quit", "exit"):
            break
        if not text:
            continue

        history.append({"role": "user", "content": text})
        try:
            reply = ask_bot(history, user)
        except Exception as err:  # rate limits, bad key, no internet...
            history.pop()  # don't save a message that got no reply
            print(f"\n[Error] {err}")
            continue

        history.append({"role": "model", "content": reply})
        print(f"\nHoliday Helper: {reply}")
        save_history(user, history)  # persist after every turn

    print("\nBye! Your chat is saved.")


if __name__ == "__main__":
    main()
