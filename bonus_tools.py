"""BONUS: function calling (tools).

A plain chatbot only produces text. With *tools*, the model can ask your code
to DO things. You hand Gemini a list of Python functions. When it decides one
is needed, it asks for it, your code runs it, and the result goes back to the
model so it can finish its answer.

How Gemini learns about a tool: the library reads each function's NAME,
DOCSTRING, and TYPE HINTS and sends that description along with the request.
So a clear docstring is how the model knows WHEN to use a tool.

The model never touches your files. It only asks. Your code decides what
actually happens.

To turn this on: open bot.py, change USE_TOOLS = False to True, restart
python app.py, and refresh the page. The gift list appears.
"""

import json
import os
import threading
from urllib.parse import quote_plus

GIFTS_FILE = "gifts.json"   # { "alice": [ {"for": "Mom", "gift": "...", "price": 20, "link": "..."} ] }

# The web server can handle two requests at once; this keeps file writes from colliding.
lock = threading.RLock()

# Added to the theme when tools are on, so Holiday Helper knows when to use them.
TOOL_RULES = """
When the shopper picks a gift, save it with the add_to_list tool.
Use show_list to read back their list and total, and remove_from_list to take a gift off."""


def _load():
    with lock:
        if not os.path.exists(GIFTS_FILE):
            return {}
        with open(GIFTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)


def _save(data):
    with lock:
        with open(GIFTS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def get_gifts(user):
    """One user's gift list plus the total cost."""
    items = _load().get(user, [])
    total = sum(i["price"] for i in items)
    return {"items": items, "total": round(total, 2)}


def make_tools(user):
    """Build the tool functions for ONE user.

    Because the functions are created inside make_tools, each one already
    knows which user's list to change.
    """

    def add_to_list(recipient: str, gift: str, price: float) -> dict:
        """Save a gift idea to the shopper's gift list.

        Args:
            recipient: Who the gift is for, e.g. "Mom".
            gift: Short name of the gift, e.g. "herb garden kit".
            price: Estimated price in dollars.
        """
        with lock:
            gifts = _load()
            item = {
                "for": recipient,
                "gift": gift,
                "price": price,
                # A search link: no Amazon API needed, student sees real listings.
                "link": "https://www.amazon.com/s?k=" + quote_plus(gift),
            }
            gifts.setdefault(user, []).append(item)
            _save(gifts)
        return {"saved": item}

    def show_list() -> dict:
        """Show every gift on the shopper's list and the total cost."""
        return get_gifts(user)

    def remove_from_list(gift: str) -> dict:
        """Remove a gift from the list by name.

        Args:
            gift: The gift name to remove (matches part of the name).
        """
        with lock:
            gifts = _load()
            items = gifts.get(user, [])
            kept = [i for i in items if gift.lower() not in i["gift"].lower()]
            gifts[user] = kept
            _save(gifts)
        return {"removed": len(items) - len(kept)}

    return [add_to_list, show_list, remove_from_list]
