"""Holiday Helper web server: a small JSON API (Flask) in front of bot.py.

Any front end can talk to these two routes: the plain HTML page in /static,
or even curl. Run it with:  python app.py

  GET  /api/state?user=alice   -> saved messages + gift list
  POST /api/chat               -> send a message, get Holiday Helper's reply
"""

import os
import re

from flask import Flask, jsonify, request, send_from_directory

import bot

app = Flask(__name__, static_folder="static", static_url_path="/static")
MAX_MESSAGE_CHARS = 1000


def clean_user(raw):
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
    except bot.SetupError as err:
        return jsonify(error=str(err)), 500
    except Exception as err:  # rate limits, bad key, no internet...
        text = str(err)
        if "429" in text or "RESOURCE_EXHAUSTED" in text:
            return jsonify(error="Gemini's free-tier limit was reached. Wait a minute, then try again."), 429
        return jsonify(error=f"Gemini request failed: {text}"), 502

    history.append({"role": "model", "content": reply})
    bot.save_history(user, history)  # only saved if Gemini answered
    return jsonify(reply=reply, gifts=bot.get_gifts(user))


if __name__ == "__main__":
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        print("No API key found. Copy .env.example to .env and paste your key.")
    print("Holiday Helper is running at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=True)
