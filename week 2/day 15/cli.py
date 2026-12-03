import os
import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

SYSTEM_PROMPT = (
    "You write professional Kenyan business emails. Given a short one-line topic, "
    "produce a complete, ready-to-send email with a clear Subject line, polite greeting, "
    "well-structured body paragraphs, and a professional sign-off."
)


def draft_email(client: genai.Client, topic: str) -> str:
    """Drafts a professional email from a short topic string."""
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.4,
    )
    user_prompt = f"Write a professional email about: {topic}"

    last_error = None
    for model_name in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=config,
                )
                return (response.text or "").strip()
            except errors.ServerError as exc:
                last_error = exc
                if exc.code == 503 and attempt == 0:
                    time.sleep(1.5)
                    continue
                break
            except errors.APIError as exc:
                raise RuntimeError(f"Gemini API error ({exc.code}): {exc.message}") from exc

    raise RuntimeError(f"All fallback models are currently busy. Last error: {last_error}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python email_drafter.py 'your email topic here'")
        sys.exit(1)

    if not os.getenv("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY not found in environment or .env file.", file=sys.stderr)
        sys.exit(1)

    topic = " ".join(sys.argv[1:]).strip()
    if not topic:
        print("Error: Topic cannot be empty.", file=sys.stderr)
        sys.exit(1)

    try:
        client = genai.Client()
        email_output = draft_email(client, topic)
        print(f"\n{email_output}")
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)