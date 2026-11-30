# Read Along: How Holiday Helper Works

You're building a chatbot named **Holiday Helper**. Holiday Helper helps you find holiday gifts for your family.
If you do the bonus at the end, it also keeps a gift list for you. This guide explains what each part of the project does, in plain
language. Read it while you look at `bot.py`.

---

## The big idea in one minute

When you chat with an AI like Gemini, it feels like one smart thing talking to you. Really, it's
a team of parts working together:

1. **You** type a message.
2. **Your Python program** collects it and sends it across the internet.
3. **Google's AI** reads it and writes a reply.
4. **Your program** shows you the reply and saves the chat.

Today, you build part 2 and part 4. Google already built part 3.

There's one more piece: a **chat window** in your web browser, so it looks and feels like a real
chatbot. Idea 7 shows how it fits in.

---

## Idea 1: What is an API?

Think about a restaurant.

- **You** are the customer. You know what you want, but you can't walk into the kitchen.
- **The waiter** takes your order to the kitchen and brings the food back.
- **The kitchen** does the hard work.

An **API** is the waiter. Your program asks for something, the API carries the request to
Google's computers, and it brings the answer back.

- Your request is called a **request**.
- The answer is called a **response**.
- The answer comes back in a format called **JSON**. It looks like a Python dictionary: labels
  with values, like `{"name": "Alice", "age": 13}`.

### What is an API key?

An **API key** is like a library card. It's a long secret code that tells Google "this request is
from me." Google uses it to know whose free-use limit to count.

**Rule #1: never share your key.** If someone else uses it, they use *your* free limit, and
strangers could misuse it. That's why we hide it in a file called `.env`.

---

## Idea 2: What is an LLM?

**LLM** stands for **large language model**. It's the AI brain that writes the replies.

Here's an easy way to picture it. You know how your phone suggests the next word when you
text? An LLM is like that, but way, way smarter. It read an enormous amount of writing, and it
learned patterns about how language works. When you give it text, it writes a helpful
continuation.

It doesn't think like a person. It's really good at spotting patterns and writing text that fits.

---

## Idea 3: The AI does NOT remember (this is the big one!)

Here's something that surprises almost everybody:

> **Every time you send a request to the API, the AI starts completely fresh. It remembers
> nothing from before.**

Imagine a friend with no memory at all. Every time you talk, they've forgotten everything. But you
hand them a printed copy of your whole conversation first. They read it, and now they know what's
going on. Then they answer.

That's how chatbots work. When ChatGPT or Gemini "remembers" what you said, it's because the app
**sends the whole conversation again** every single time.

So **your program has to be the memory.** It keeps a list of every message and sends the whole
list with each new question.

```python
history = [
  {"role": "user",  "content": "I need a gift for my mom. She loves gardening."},
  {"role": "model", "content": "Nice! What's your budget?"},
  {"role": "user",  "content": "$20"},
]
```

- `"user"` means you said it.
- `"model"` means the AI said it.

**Try it later:** run Holiday Helper, then comment out the line that sends the history. Watch Holiday Helper forget
everything. That's the stateless API in action.

---

## Idea 4: Giving Holiday Helper a personality

How does Holiday Helper know it's a gift helper? We give it instructions before the chat starts. This is
called a **system instruction** (some people say "system prompt").

Think of it like a character card in a game. It tells the AI who to be and what rules to follow.

```python
THEME = """You are Holiday Helper, a friendly personal shopping assistant for holiday gifts.
Start by asking about the person they're shopping for: interests, personality, and what they
already have. Ask for the budget early. Ask one or two questions at a time, never a long list.
Then suggest 3 gift ideas that fit the budget. For each, give the gift, a rough price, and one
sentence on why it suits that person. Also offer one cheaper or DIY alternative.
Never go over the budget. Prices are estimates from general knowledge: say so, and never claim
you checked live prices or deals.
End with a follow-up question that narrows things down. Keep replies under 150 words."""
```

The AI reads this first, every time. You never see it in the chat, but it shapes every answer.

Each part of the prompt has a job:
- **Who it is:** "a friendly personal shopping assistant."
- **What to ask first:** the person's interests, then the budget. "One or two questions at a time"
  keeps it from firing off ten questions at once.
- **What to give back:** 3 ideas, with a price and a reason, plus a cheaper option.
- **Rules:** never go over the budget.
- **How to end:** a follow-up question, and a length limit.

**Why "never claim you checked live prices"?** The AI can't look up today's prices. It only knows
what it learned in training. Without that rule it might sound sure about a price it just guessed.
Telling it the limits of what it can do is part of writing a good prompt.

**Try it later:** test it with this: *"I'm looking for a gift for my mom who loves cooking and
traveling. My budget is $50."* Then change `THEME` so Holiday Helper talks like a pirate, an elf, or a
robot. Run it again and see what changes. Writing good instructions like this is called **prompt engineering**.

---

## Idea 5: Saving the chat (a tiny database)

Right now, the history list lives in your computer's **memory (RAM)**. When the program stops,
RAM is wiped clean. So the next time you run Holiday Helper, it would forget you, even though your program
sends history to the AI.

To fix this we need **persistence**, which just means *saving data so it survives*. We save it in a
file on your computer.

We use a **JSON file**, and the key is your **username**:

```json
{
  "alice": [ {"role": "user", "content": "Hi!"}, {"role": "model", "content": "Hello!"} ],
  "bob":   [ ... ]
}
```

Think of it like a row of lockers. Each locker has a name on it (the username) and holds that
person's messages. When Alice chats, the program opens only Alice's locker. Bob's messages
never get sent anywhere.

A **database** is just an organized place to store data. Big apps use fancy ones like MongoDB or
Postgres. Our JSON file works the same way, and you can open it and read it yourself, which makes
it great for learning.

---

## Idea 6: Keeping secrets safe on GitHub

When you post your project on GitHub, **anyone in the world can see it.** So we must keep two
things off it:

- Your **API key** (in `.env`)
- Your **private chats** (in `chats.json` and `gifts.json`)

The file `.gitignore` is a "do not upload" list. It already has those files on it.

**Before you push, always run `git status` and check that `.env` is not in the list.**

If you ever accidentally upload a key, don't panic: go to Google AI Studio, delete that key, and
make a new one. (Deleting the file isn't enough, because GitHub remembers old versions.)

---

## Idea 7: The front end and the back end

Picture a vending machine.

- The **glass window and buttons** are what you see and touch. That's the **front end**. In our
  project it's the chat window in your browser, made with HTML, CSS, and JavaScript.
- The **machinery inside** is the **back end**. That's your Python program. It remembers, calls
  the AI, and saves your data.

The two talk through an API too. This time it's *your own* API. The chat window sends a request to
your Python server, and the server sends back JSON like `{"reply": "...", "gifts": {...}}`.

Your server has two **routes** (think of them as doors):

| Route | What it does |
|---|---|
| `GET /api/state?user=alice` | Hands the page Alice's saved chat and gift list |
| `POST /api/chat` | Takes a new message, asks the AI, and sends back the reply |

**Why does the back end hold the API key, instead of the web page?** Anyone can look at a web
page's code ("View Source"). A key hiding in the front end would get stolen in seconds. So the
key stays in the back end, and the page only talks to *your* server.

---

## Read along: the code, piece by piece

Open `bot.py` and follow along.

### Piece 1: Setup at the top
```python
load_dotenv()
client = genai.Client()   # made the first time it's needed (inside get_client)
```
`load_dotenv()` reads your secret key from `.env`. `genai.Client()` creates your connection
to Google's AI. Think of it as picking up the phone before you call.

### Piece 2: Saving and loading
```python
def load_json(path): ...
def save_json(path, data): ...
```
Two small helpers. One reads a file into a Python dictionary. The other writes it back. If the
file doesn't exist yet (your first time), loading gives you an empty dictionary.

### Piece 3: Talking to the AI
```python
response = client.models.generate_content(
    model=MODEL,
    contents=to_contents(history[-MAX_HISTORY:]),
    config=types.GenerateContentConfig(system_instruction=THEME),
)
```
This is the **API request**. It sends two things:
- `contents`: your conversation so far (only the last 30 messages, so it stays small)
- `system_instruction`: Holiday Helper's personality

`response.text` is the reply.

### Piece 4: The chat loop (terminal version)
```python
while True:
    text = input("You: ")
    history.append({"role": "user", "content": text})
    reply = ask_bot(history, user)
    history.append({"role": "model", "content": reply})
    save_history(user, history)
```
A `while True` loop runs forever until you type `quit`. Each time around:

1. Get your message
2. Add it to the history
3. Send everything to the AI
4. Add the AI's reply to the history
5. Save to the file

That's the whole chatbot, running in the terminal. Now let's put a chat window on it.

### Piece 5: The web server (`app.py`)
```python
@app.post("/api/chat")
def chat():
    body = request.get_json()          # the message the chat window sent
    ...                                 # (checks the username and message)
    history = bot.get_history(user)
    history.append({"role": "user", "content": message})
    reply = bot.ask_bot(history, user)
    history.append({"role": "model", "content": reply})
    bot.save_history(user, history)
    return jsonify(reply=reply, gifts=bot.get_gifts(user))
```
This is a **route**. It does the same steps as the terminal loop, but the message arrives from the
browser instead of from `input()`, and the answer goes back as JSON instead of `print()`.

### Piece 6: The chat window (`static/index.html`)
```javascript
const res = await fetch("/api/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ user, message: text }),
});
const data = await res.json();
addMessage("model", data.reply);
renderGifts(data.gifts);
```
`fetch` is the browser's way of making an API request. It's the same idea as the request to
Gemini, except this one goes to *your* server. When the reply comes back, the page draws a new
bubble and updates the gift list.

---

## Bonus: Giving Holiday Helper "hands" (tools)

*Finished everything else? This part is optional, and it's the coolest one. The chatbot works
fine without it.*

On its own, an AI can only write words. It can't save anything. So we give it **tools**, which are
Python functions it's allowed to ask us to run.

Holiday Helper gets three tools:

| Tool | What it does |
|---|---|
| `add_to_list` | Saves a gift (who it's for, what it is, the price) |
| `show_list` | Shows your list and adds up the total cost |
| `remove_from_list` | Takes a gift off the list |

Here's what happens when you say *"Add the herb garden kit for Mom, about $20"*:

1. The AI realizes you want to save a gift.
2. It **asks** to run `add_to_list` with the details.
3. Your program runs the function, which writes to `gifts.json`.
4. The AI gets the result and tells you "Done!"

Important: **the AI never touches your files.** It only asks. Your code does the work. You're
always in charge.

### From chatbot to agent

Here's a ladder. Each step does more than the one before:

1. **A plain chatbot** (like our main project): you send text, it sends text back. It can only talk.
2. **Function calling** (this bonus): the AI can *ask* your code to run a function, then use the
   answer. This is the key ingredient of agents.
3. **An agent**: the AI does that in a *loop*. It picks a step, uses a tool, looks at what
   happened, then picks the next step, until the job is done.

Holiday Helper's bonus is step 2, with a small taste of step 3. If you ask it to "add the herb kit and the
cookbook, then tell me my total," it can use `add_to_list` twice and then `show_list`, all in one
turn. But it only has three tools and one small job. Real agents use the same idea with longer
loops and many more tools.

**Think about it:** what one new tool would make Holiday Helper feel more like an agent? A tool that
searches for products? One that checks your budget before saving a gift?

Each tool has a short description (called a **docstring**) right under its name. The AI reads
those descriptions to figure out *when* to use each tool.

### Why don't we connect to Amazon?

Amazon doesn't offer a public tool for editing wish lists, and sneaking around that isn't allowed
or reliable. So Holiday Helper makes its own list. For each gift, it makes a **search link** like
`amazon.com/s?k=herb+garden+kit`. You click it to see real products and real prices.

### Bonus piece: The tools (`bonus_tools.py`)
```python
def add_to_list(recipient: str, gift: str, price: float) -> dict:
    """Save a gift idea to the student's gift list."""
    ...
```
The three gift tools live in `bonus_tools.py`, inside a function called `make_tools(user)`, so each
tool already knows whose list to change. Look at the text right under each function's name (the
*docstring*). That's what Gemini reads to decide when to use it.

### Turn it on
1. Read through `bonus_tools.py`.
2. In `bot.py`, change `USE_TOOLS = False` to `USE_TOOLS = True`.
3. Restart `python app.py` and refresh the page. A gift list tag appears next to the chat.
4. Say: *"Add the herb garden kit for Mom, about $20."* and watch the list fill in.

What changed? `ask_bot` now also sends the three tools (and a few extra rules) to Gemini.
Gemini asks, and your code does the saving.

---

## Challenges to try

1. **Easy:** Change the theme so Holiday Helper talks like a different character.
2. **Easy:** Change `MAX_HISTORY` to 4. Chat for a while, then ask what you said at the start.
   What happens, and why?
3. **Medium:** Open `chats.json` after chatting. Can you find your messages?
4. **Medium:** Run the program as two different usernames. Do they remember different things?
5. **Hard (bonus):** After turning on the tools, add a new tool called `set_budget` that saves a spending limit.
   *(Stuck? The README's "Make it better" section has ideas, including a tool that saves a pasted product link.)*
6. **Medium:** In your browser, press F12 and open the **Network** tab. Send a message and click
   the `chat` request. Can you find the JSON you sent and the JSON that came back?
7. **Easy:** Open `static/index.html` and change the colors at the top of the `<style>` section.
   Refresh the page. What changed?
8. **Easy:** Push the budget rule. Ask for a gift under $10, then say "actually, I'll spend $100." What
   does the bot do? Change a line of `THEME` and test again.

---

## Word list

| Word | Easy meaning |
|---|---|
| **API** | A waiter that carries your request to a computer and brings back the answer |
| **API key** | A secret code, like a library card, that says the request is from you |
| **JSON** | A way to write data as labels and values |
| **LLM** | The AI brain that writes replies, trained on lots of text |
| **Stateless** | Remembers nothing between requests |
| **System instruction** | Secret rules that tell the AI who to be |
| **History** | The list of every message so far |
| **Persistence** | Saving data so it's still there later |
| **Database** | An organized place to store data |
| **Tool** | A Python function the AI can ask us to run |
| **Function calling** | When the AI asks your code to run a function and uses the result |
| **Agent** | An AI that uses tools in a loop: choose a step, act, check the result, repeat |
| **Prompt engineering** | Writing instructions that get better answers from an AI |
| **Rate limit** | The most requests you're allowed to make in a time period |
| **Front end** | The part you see and click, like the chat window in your browser |
| **Back end** | The part behind the scenes, like your Python server |
| **Route** | A web address on your server that does one job, like `/api/chat` |
| **fetch** | The browser's way of making an API request |

---

## Remember

- Never share your API key.
- Don't type real personal info (addresses, phone numbers) into your bot. Your messages are sent
  to Google's servers.
- Holiday Helper's price ideas are **estimates**. Always check the real price before you buy.
