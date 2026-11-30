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
import threading

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # reads GEMINI_API_KEY (and optional GEMINI_MODEL) from .env

# ---------------------------------------------------------------- settings
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")  # change in .env if needed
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

# The web server can handle two requests at once. This lock makes them take
# turns when reading and writing the JSON file, so they can't collide.
lock = threading.RLock()


class SetupError(RuntimeError):
    """Raised when something is missing before we can talk to Gemini."""


_client = None


def get_client():
    """Create the Gemini connection the first time we need it."""
    global _client
    if _client is None:
        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            raise SetupError(
                "No API key found. Copy .env.example to .env and paste your key "
                "from https://aistudio.google.com/apikey"
            )
        _client = genai.Client()  # finds the key in the environment
    return _client


# ------------------------------------------------------------ JSON storage
def load_json(path):
    """Return the file's contents, or an empty dict on first run."""
    with lock:
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


def save_json(path, data):
    with lock:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def get_history(user):
    """All saved messages for one user (a list, empty if they're new)."""
    return load_json(CHATS_FILE).get(user, [])


def save_history(user, history):
    with lock:
        chats = load_json(CHATS_FILE)
        chats[user] = history
        save_json(CHATS_FILE, chats)


def get_gifts(user):
    """The user's gift list. Always empty unless the bonus (USE_TOOLS) is on."""
    if not USE_TOOLS:
        return {"items": [], "total": 0}
    import bonus_tools
    return bonus_tools.get_gifts(user)


# ------------------------------------------------------------- the AI call
def to_contents(history):
    """Turn our saved messages into the format the API expects."""
    return [
        types.Content(role=m["role"], parts=[types.Part(text=m["content"])])
        for m in history
    ]


def ask_bot(history, user):
    """Send the conversation to Gemini and return the reply text.

    The API is STATELESS: it remembers nothing between calls. The only
    reason Holiday Helper "remembers" is that we send the history every time.
    """
    config = types.GenerateContentConfig(system_instruction=THEME)

    if USE_TOOLS:  # BONUS: also give Gemini the gift-list tools
        import bonus_tools
        config = types.GenerateContentConfig(
            system_instruction=THEME + bonus_tools.TOOL_RULES,
            tools=bonus_tools.make_tools(user),
        )

    response = get_client().models.generate_content(
        model=MODEL,
        contents=to_contents(history[-MAX_HISTORY:]),
        config=config,
    )
    return response.text or "I couldn't come up with a reply. Try asking another way."


# ---------------------------------------------- terminal version (optional)
def main():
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
