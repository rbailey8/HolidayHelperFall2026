"""Holiday Helper web server: a small JSON API (Flask) in front of bot.py.

Any front end can talk to these two routes: the plain HTML page in /static,
or even curl. Run it with:  python app.py

  GET  /api/state?user=alice   -> saved messages + gift list
  POST /api/chat               -> send a message, get Holiday Helper's reply
"""

import re

from flask import Flask, jsonify, request, send_from_directory

import bot

app = Flask(__name__)  # serves files in the static/ folder automatically
MAX_MESSAGE_CHARS = 1000


def clean_user(raw: str | None) -> str | None:
    """Usernames become keys in our JSON files, so keep them simple and safe."""
    name = re.sub(r"[^a-z0-9_-]", "", str(raw or "").strip().lower())[:30]
    return name or None


@app.get("/")
def home():
    """Serve the reference chat page (static/index.html)."""
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/state")
def state():
    """Everything a front end needs to draw the screen for one user."""
    user = clean_user(request.args.get("user"))
    if not user:
        return jsonify(error="Add a username, like ?user=alice."), 400
    return jsonify(
        messages=bot.get_history(user),
        gifts=bot.get_gifts(user),
        tools=bot.USE_TOOLS,  # tells the page whether to show the gift list
    )


@app.post("/api/chat")
def chat():
    """Add the user's message, ask Gemini, save the chat, return the reply."""
    body = request.get_json(silent=True) or {}
    user = clean_user(body.get("user"))
    message = str(body.get("message") or "").strip()

    if not user:
        return jsonify(error="Send a username with your message."), 400
    if not message:
        return jsonify(error="Type a message first."), 400
    if len(message) > MAX_MESSAGE_CHARS:
        return jsonify(error=f"Keep messages under {MAX_MESSAGE_CHARS} characters."), 400

    history = bot.get_history(user)
    history.append({"role": "user", "content": message})

    try:
        reply = bot.ask_bot(history, user)
    except Exception as err:  # busy server, free-tier limit, no internet...
        return jsonify(error=f"Gemini couldn't answer. Wait a minute and try again.\n\n({err})"), 502

    history.append({"role": "model", "content": reply})
    bot.save_history(user, history)  # only saved if Gemini answered
    return jsonify(reply=reply, gifts=bot.get_gifts(user))


if __name__ == "__main__":
    print("Holiday Helper is running at http://127.0.0.1:5050")
    # threaded=False: handle one request at a time, so two requests can never
    # write to chats.json at the same moment and erase each other's messages.
    app.run(host="127.0.0.1", port=5050, debug=True, threaded=False)
