"""Quick check: is my Gemini API key working, and can I reach the model?

Run it any time the chatbot isn't answering:

    python3 api_call_test.py

It uses the same key (.env) and the same model (bot.MODEL) as the app,
so if this passes, the app's Gemini call should work too.

Also works as an automated test:  python3 -m pytest api_call_test.py
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()  # read the key from .env


def test_api_key_exists() -> None:
    """The key must be in .env before anything else can work."""
    assert os.getenv("GEMINI_API_KEY"), "No API key found. Copy .env.example to .env and paste your key."


def test_api_call() -> None:
    """Send one tiny message to Gemini and make sure text comes back."""
    import bot  # imported here so a missing key fails the first test, not this file
    response = bot.client.models.generate_content(
        model=bot.MODEL,
        contents="Reply with just the word: OK",
    )
    assert response.text, "Gemini answered, but the reply was empty."


def explain(error: Exception) -> str:
    """Turn a scary error into a plain-English hint."""
    text = str(error)
    if "401" in text or "API key not valid" in text:
        return "Your API key is wrong. Get a new one at https://aistudio.google.com/apikey"
    if "403" in text:
        return "Your key isn't allowed to use this model."
    if "404" in text:
        return "That model name wasn't found. Check MODEL in bot.py or GEMINI_MODEL in .env."
    if "429" in text:
        return "You hit the free-tier limit. Wait a minute and try again."
    if "503" in text:
        return "Gemini is busy right now. Try again later, or try another model."
    if "504" in text or "timed out" in text.lower():
        return "Gemini took too long to answer. Try again, or try another model."
    return "Something else went wrong. Read the error above."


def main() -> None:
    print(f"Testing model: {os.getenv('GEMINI_MODEL') or 'the default in bot.py'}\n")

    try:
        test_api_key_exists()
        print("PASS  API key found")

        test_api_call()
        print("PASS  Gemini answered")
    except Exception as error:
        print(f"FAIL  {error}\n")
        print(f"Hint: {explain(error)}")
        sys.exit(1)  # a non-zero exit code means "the test failed"

    print("\nAll good! Your key and model are working.")


if __name__ == "__main__":
    main()
