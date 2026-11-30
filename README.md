# Holiday Helper: build a holiday gift chatbot

A one-session workshop project. You will build the **backend** of a chatbot in Python, get a free
API key, talk to a real AI model, give the bot a personality, make it remember, and save its memory
to a file. Then you give it a **chat window** in the browser (a finished one is included, so you can focus on the Python) and push it all to your own GitHub repo.

At the end there's an optional **bonus**: function calling, so Holiday Helper can save gifts to a list.

## What you'll build

```
 Browser chat window ---(1) POST /api/chat {user, message} ---> app.py (Flask server)
                                                                   |
                                                         bot.py adds your message to history,
                                                         sends theme + history to Gemini
                                                                   v
                                                           Gemini API (Google)
                                                                   |
                                                         a reply from the model
                                                                   v
 Browser chat window <--(2) JSON {reply, gifts} -------- app.py saves chats.json / gifts.json
```

Two halves:
- **Back end** (Python): `app.py` + `bot.py`. Remembers, calls the AI, saves data, keeps the key secret.
- **Front end** (what you see in the browser): the chat window. It's provided:
  `static/index.html`, plain HTML, CSS, and JavaScript, so you can focus on the Python.

Files:

| File | Purpose |
|---|---|
| `bot.py` | The brain: theme, saved chats, the Gemini request. Also runs as a terminal chat |
| `app.py` | The web server: two routes the chat window talks to |
| `bonus_tools.py` | **Bonus:** function calling, so Holiday Helper can save gifts to a list (off until you turn it on) |
| `static/index.html` | A finished chat window (plain HTML/CSS/JavaScript, nothing to install) |
| `chats.json` | Created on first run. Saved conversations, keyed by username |
| `gifts.json` | Bonus only: created when tools are on. Saved gift lists, keyed by username |
| `.env` | Your secret API key (never committed) |
| `.gitignore` | Tells Git to skip `.env`, `chats.json`, and `gifts.json` |
| `requirements.txt` | The Python packages to install |

---

## The big concepts

### 1. What an API is

An **API** (application programming interface) is a way for one program to ask another program to do
something. Your code is the **client**. Google's servers are the **server**.

- You send a **request** over the internet (HTTPS): "here is a conversation, please reply."
- The server sends back a **response**, usually as **JSON** (structured text, like a Python dict).
- The `google-genai` library hides the raw HTTP. You call `client.models.generate_content(...)`
  and it builds the request and parses the response for you.

An **API key** is a password that identifies *you* to the server so Google knows whose quota to
use. Treat it like a password: it goes in `.env`, never in your code, never on GitHub.

**Rate limits:** the free tier caps how many requests per minute, tokens per minute, and requests
per day you can make. Hit the cap and you get an error (HTTP 429). Limits are per project and
change over time, so check the AI Studio rate limit page.

### 2. What an LLM is, and how the API differs from the chat app you use daily

An **LLM** (large language model) reads text and predicts a useful continuation. It works in
**tokens** (word pieces, roughly 3/4 of a word).

The most important idea in this workshop:

> **The API is stateless. The model remembers nothing between calls.**

Apps like ChatGPT, Gemini, or Claude *feel* like they remember because the app keeps your whole
conversation and **re-sends all of it** with every new message. The model re-reads the entire
conversation each time.

| | Chat app you use daily | The raw API (this project) |
|---|---|---|
| Who stores the conversation? | The app | **You** (your code) |
| Who builds the personality? | The company | **You** (system instruction) |
| Does the model remember? | No, the app re-sends history | No, **you** re-send history |
| Can it use tools? | Built in | Only the ones **you** give it |

So when you build a chatbot, *you* are building the part of the app that remembers.

**Context window:** the maximum amount of text the model can read in one request. Current Gemini
models accept around a million tokens, far more than a casual chat will ever use. Long chats still
cost more quota and arrive slower, which is why `bot.py` sends only the last 30 messages
(`MAX_HISTORY`) while saving everything.

### 3. The system instruction (the theme)

A **system instruction** is standing text sent with every request that tells the model who it is
and how to behave. It is separate from the conversation: it is not saved in `chats.json` and the
user never sees it, but the model reads it first every time.

Look at `THEME` in `bot.py`. Changing that one string changes the bot completely. Prompt
engineering starts here: be specific, give rules ("ask the budget first"), give a format ("3 ideas
at a time"), give a length limit.

Our theme has five jobs. Each line of `THEME` does one of them:
1. **Who the bot is:** a friendly personal shopping assistant.
2. **What to ask first:** the person's interests, personality, and what they already have, then the budget, one or two questions at a time.
3. **What to give back:** 3 ideas, each with a rough price and one sentence on why it fits, plus one cheaper or DIY alternative.
4. **Hard rules:** never go over the budget, and never claim to have checked live prices.
5. **How to end and how long:** a narrowing follow-up question, under 150 words.

The "never claim live prices" rule matters. The model has no way to look up today's prices, so we
tell it not to pretend. Students can test this: does the bot obey when you push it?

### 4. Memory = a list you re-send

Conversation history is just a Python list:

```python
history = [
  {"role": "user",  "content": "Gift ideas for my mom? She likes gardening."},
  {"role": "model", "content": "Nice! What's your budget?"},
  {"role": "user",  "content": "$20"},
]
```

Each turn: append the user's message, send the **whole list**, append the model's reply. Roles
alternate `user` / `model`. Delete the re-sending and the bot instantly forgets.

### 5. Databases and persistence

A Python list lives in RAM. **When the program exits, it is gone.** To remember across runs you
need **persistence**: writing data somewhere that survives.

We use a **JSON file** with the **username as the key**:

```json
{
  "alice": [ {"role": "user", "content": "..."}, {"role": "model", "content": "..."} ],
  "bob":   [ ... ]
}
```

Why JSON for a workshop: no installs, you can open the file and *see* your data, and it works the
same way a real database does.

How real products do it:
- **Document databases** (MongoDB, Firestore, DynamoDB) store one document per conversation. This
  is what our JSON file mimics, so moving to one later is a small step.
- **Relational databases** (SQLite, Postgres, MySQL) use tables (`users`, `conversations`,
  `messages`) linked by IDs. Great for queries like "all of Alice's chats from December."
- Many production apps use Postgres with a JSON column to get both.

Only the **current user's** list is sent to the API. Bob's messages never leave your machine
when Alice chats.

### 6. Secrets and Git

- `.env` holds `GEMINI_API_KEY`. The code loads it with `python-dotenv`.
- `.gitignore` lists `.env`, `chats.json`, and `gifts.json` so Git never uploads them.
- **If you ever commit a key by accident, delete the key in AI Studio and make a new one.**
  Removing it from the file is not enough because Git remembers history.
- Privacy: everything in a chat is sent to Google's servers. Don't type real addresses, phone
  numbers, or private details into your bot.

### 7. Front end and back end

Picture a vending machine. The glass window and buttons are what you see and touch: the **front
end**. The machinery inside is the **back end**. Here, the front end is the chat window in the
browser (HTML, CSS, and JavaScript), and the back end is your Python server.

They talk through your own small API, again as JSON:

| Route | What it does |
|---|---|
| `GET /api/state?user=alice` | Returns Alice's saved messages and gift list, so the page can draw itself |
| `POST /api/chat` | Takes `{user, message}`, asks Gemini, saves the chat, returns `{reply, gifts}` |

The front end uses `fetch()` to call these routes, the browser's version of making an API request.

**Why not call Gemini straight from the browser?** Anything in a web page can be read by anyone
(View Source), so an API key in the front end would be stolen. The key stays in the back end, and
the page only ever talks to *your* server.

Because the two halves only share the JSON contract, you can swap in a different front end without touching the back end.

### 8. Bonus: tool use (the beginnings of "agents")

This part is optional. The core chatbot works without it. You turn it on at the end (see
**Bonus: function calling** below).

A plain chatbot only produces text. A bot with **tools** can *do* things. You give the model a list
of Python functions (name, description, parameters). When it decides one is needed, it asks to
call it, your code runs it, and the result goes back to the model so it can finish its answer.

In `bonus_tools.py` the tools are `add_to_list`, `show_list`, and `remove_from_list`. The model reads
each function's **docstring** to know when and how to use it, so good docstrings matter.

```
You: "Add the herb kit for Mom, about $20"
  -> model decides to call add_to_list(recipient="Mom", gift="herb garden kit", price=20)
  -> your function writes to gifts.json and returns {"saved": ...}
  -> model replies: "Done! Your list total is $20."
```

The model never touches your files itself. It only *asks*, and your code decides what happens.

**Where this fits: from chatbot to agent.**

1. **Plain LLM:** text in, text out. The model can only talk.
2. **Function calling (this bonus):** the model can ask your code to run a function and use the
   result. This is the core ingredient of agents.
3. **Agent:** the model does this in a *loop*. It decides what to do, calls a tool, looks at the
   result, and decides the next step, until the goal is met.

Our bonus is function calling with a small taste of the agent loop. The Gemini library runs the
function and feeds the result back automatically, and the model can chain several calls in one
turn (for example, add two gifts, then call `show_list` to report the total). It's still tightly
bounded: three tools, one list, and the model never plans a long task or picks its own goals.
Real agents use the same pattern with longer loops and more tools. So it's fair to call the bot
"a first step toward an agent," not a full one.

**Discussion question for the workshop:** what would make this *more* of an agent? Ideas: a tool
that searches for products, a tool that checks the budget before saving a gift, or letting the
bot decide on its own to ask a follow-up question.

Why search links instead of the Amazon API? Amazon shut down its official wish list API, and the
unofficial scrapers are fragile and against Amazon's terms. So each item gets a link like
`amazon.com/s?k=herb+garden+kit`. You manage the list; the student clicks through for real prices.

---

## How one turn works, step by step

1. You type in the chat window. The browser sends `POST /api/chat` with your username and message.
2. `app.py` checks the input (username cleaned, message not empty or too long) and loads that
   user's `history` from `chats.json`.
3. Your message is appended to `history` as a `user` message.
4. `ask_bot()` sends the **system instruction + last 30 messages** to Gemini. (Bonus: the tool list goes along too.)
5. *(Bonus, only when tools are on.)* If Gemini asks to call a tool, the SDK runs your Python function and sends the result back
   automatically (automatic function calling), then Gemini writes the final reply.
6. The reply is appended to `history` as a `model` message and saved to `chats.json`.
7. `app.py` returns `{reply, gifts}`. The page draws Holiday Helper's bubble (and updates the gift list, if the bonus is on).
8. If anything fails (rate limit, bad key, no internet), nothing is saved for that message, and the
   page shows a plain error so the chat never has a question with no answer.

Note: only the plain text turns are saved. The tool calls happen inside step 5 and are not stored
in `chats.json`, which keeps the saved file simple.

---

## Setup

1. **Get a free API key:** go to https://aistudio.google.com/apikey and create a key. No credit
   card needed for the free tier.
2. **Create a virtual environment and install packages:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Add your key:** copy `.env.example` to `.env` and paste your key after `GEMINI_API_KEY=`.
4. **Run it:**
   ```bash
   python app.py
   ```
   Then open http://127.0.0.1:5050 in your browser. (Want a plain terminal chat instead? Run
   `python bot.py`.)
5. If you get a "model not found" or quota error, open `.env` and set `GEMINI_MODEL` to another
   model from the Gemini models page, since available free-tier models change over time.

## Workshop plan (about 2 hours, plus an optional bonus)

| Time | Step | Concept |
|---|---|---|
| 10 min | Intro: how a chatbot really works | API, stateless, LLM |
| 15 min | Get a key, set up `.env`, make one request | API keys, secrets |
| 15 min | Add the system instruction | Prompting, theme |
| 20 min | Chat loop with `history` (in the terminal) | Memory by re-sending |
| 15 min | Save and load `chats.json` by username | Persistence, databases |
| 15 min | Wrap it in a web server (`app.py`) and test the routes | Routes, JSON, front vs back end |
| 15 min | Tour the chat window: it's provided, so just see how `fetch` calls your routes | Front end, `fetch` |
| 10 min | Create a repo, check `.gitignore`, push | Git, GitHub |
| 10 min | Demo | |
| 30 min | **Bonus:** function calling (below) | Tool use, agents |

**Short on time (90 minutes)?** Hand out `app.py` ready-made (it's about 70 lines), skip the web
server step, and skip the bonus.

## Bonus: function calling (about 30 minutes)

The chatbot is finished without this. Do it last, once everyone's code works.

1. Open `bonus_tools.py` and read it. There are three small functions (`add_to_list`,
   `show_list`, `remove_from_list`). Notice the docstring under each one: that's how Gemini learns
   what each tool is for.
2. In `bot.py`, change `USE_TOOLS = False` to `USE_TOOLS = True`.
3. Restart `python app.py` and refresh the page. A gift list tag appears next to the chat.
4. Tell Holiday Helper: *"Add the herb garden kit for Mom, about $20."* Watch the list fill in.
5. Open `gifts.json` and find what the tool saved.

What changed? Only three things: `ask_bot()` now also sends the tool list (plus a few extra theme
rules) to Gemini, your Python functions do the saving, and the page shows the list when the server
says tools are on. The model never touches your files. It only *asks*.

**Experiment:** rewrite one tool's docstring to something vague, like "does stuff." Does Holiday Helper still
use the tool correctly? What does that tell you about how the model picks tools?

## How this meets the brief

The workshop brief asked for a personalized, budget-conscious shopping assistant. Here's what is
covered, and what is honestly out of scope for a first workshop:

| Goal in the brief | How it's covered | Status |
|---|---|---|
| Ask engaging questions about the recipient and the budget | The `THEME` prompt | Core |
| Budget-conscious recommendations with affordable alternatives | `THEME`: 3 ideas, why each fits, a cheaper or DIY option, never over budget | Core |
| Friendly, proactive personality that narrows things down | `THEME`: follow-up questions, short replies | Core |
| Creative freedom over personality, design, and functionality | Edit `THEME`, the colors in `static/index.html`, or add tools | Core, plus challenges |
| Keep track of picks and the total | Gift list and total in `bonus_tools.py` | Bonus |
| Real-time deal comparisons | Not included. See below | Out of scope |

**Why live deal comparison is left out:** the model can't see today's prices, and getting them
needs a shopping data source (an API or search tool). That means more accounts, keys, and things
that can break, which would crowd out the core lessons. Instead, the bot gives estimated prices and
says so, and the bonus gives each gift an Amazon *search* link so the shopper can check real prices
on Amazon themselves.

The example from the brief works as a test: *"A gift for my mom who loves cooking and traveling,
$50 budget."* It's the first starter chip on the page.

## Make it better

Ideas for after the workshop, from quick wins to bigger projects. None of these are required.

**Easy (minutes)**
- Change the personality in `THEME`: a pirate, an elf, a grandma who loves a bargain.
- Add your own rules: "always include one idea under $10," or "suggest wrapping ideas."
- Restyle the chat window: colors and fonts are in the `<style>` block at the top of `static/index.html`.
- Change the starter chips (the buttons under the chat) to your own examples.

**Medium (30 to 60 minutes)**
- **Budget tracking:** add a `set_budget` tool in `bonus_tools.py`, and have `show_list` report how much is left.
- **Paste a product link:** the Amazon link goes to search results, not one product. Add a tool so
  the shopper can paste the exact product link after they find it:
  ```python
  def set_link(gift: str, url: str) -> dict:
      """Save a specific product link for a gift already on the list.

      Args:
          gift: The gift name to update (matches part of the name).
          url: The product link the shopper pasted. Must start with https://
      """
      if not url.startswith("https://"):
          return {"error": "Links must start with https://"}
      # find the matching item in the user's list, set item["link"] = url, save, return it
  ```
  The page already shows whatever is in `link`, so it just works. Two things to know: the bot
  can't open the link or check the price, it only stores the text, and the `https://` check keeps
  odd input from turning into a link on the page.
- Add a delete button next to each gift (a new route in `app.py` and a button on the page).
- Trim or summarize long chats: when history passes 30 messages, ask the model to summarize the old ones.

**Hard (a project)**
- **A small catalog with RAG.** RAG (retrieval-augmented generation) means looking up relevant
  information first and putting it into the prompt, so the model answers from real data instead of
  memory. Make a `products.json` of about 20 gifts with a name, price, and tags. Before each
  request, find items that match the budget and interests and paste them into the prompt as
  "products you can recommend." (Or expose the lookup as a tool, so the model asks for it.) The
  prices are your own data, not live prices, so this teaches the idea without delivering real deals.
  Live deals would use the same pattern with a live data source.
- Save a profile for each person being shopped for ("Mom: cooking, travel").
- Swap the JSON file for SQLite (`sqlite3` is built into Python).

## Pushing to GitHub

```bash
git init
git add .
git status        # check that .env, chats.json, gifts.json are NOT listed
git commit -m "Holiday Helper chatbot"
# create an empty repo on github.com, then:
git remote add origin https://github.com/YOUR-USERNAME/holiday-helper.git
git branch -M main
git push -u origin main
```
# HolidayHelper
# HolidayHelperFall2026
# HolidayHelperFall2026
