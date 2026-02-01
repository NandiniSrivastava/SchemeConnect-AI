#!/usr/bin/env python3
"""Quick script to verify your OpenAI/ChatGPT API key works."""

import os
from dotenv import load_dotenv
import openai

load_dotenv()

# Use OPENAI_API_KEY from .env, or set it here for a one-off test (avoid committing real keys)
api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY_LOCAL")

if not api_key:
    print("No API key found. Set OPENAI_API_KEY in .env or in this script.")
    exit(1)

openai.api_key = api_key

def check_key():
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Reply with exactly: OK"}],
            max_tokens=10,
        )
        reply = response.choices[0].message.content.strip()
        print("API key is valid.")
        print("Model reply:", reply)
        return True
    except Exception as e:
        print("API key check failed:", e)
        return False

if __name__ == "__main__":
    check_key()
