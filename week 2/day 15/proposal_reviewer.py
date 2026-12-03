import argparse
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

SYSTEM_PROMT = """
You are an experienced freelance proposal coach helping developers and technical freelancers
write high-converting client bids.

When given a draft freelance proposal, respond with ONLY these three clearly labeled sections:
1. Strength: Identify ONE specific thing the proposal does well (e.g., clear scope grasp, relevant proof, concise tone).
2. Weakness: Identify ONE specific flaw holding it back (e.g., generic opening, missing timeline/question, feature-dumping instead of client outcome).
3. Rewritten Opening Sentence: Provide ONE punchy, client-focused opening sentence that hooks the reader immediately.

Keep feedback direct, constructive, and actionable.
"""
def review_proposal(client: genai.Client, proposal_text: str) -> str:
    """Reviews a freelance proposal and returns one strength, one weakness, and a rewritten opening."""
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMT,
        temperature=0.35,
    )
    prompt = f"Review this freelance proposal:\n\n{proposal_text.strip()}"

    last_error = None
    for model_name in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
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
                raise RuntimeError(f"Gemini API error ({exc.code}):{exc.message}") from exc
    raise RuntimeError(f"All fallback models are busy. Last error: {last_error}")
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="proposal-reviewer",
        description="Get one strength, one weakness, and a written opening sentence for a freelance proposal.",
        )
    parser.add_argument(
        "proposal",
        nargs="?",
        help="Short freelance proposal text in quotes (optional if using --file or --stdin).",

    )
    parser.add_argument(
        "--file",
        default=None,
        help="Path to a text file containing the draft proposal.",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read multi-line proposal text from standard input (end with Ctrl+Z the Enter on Windows).",
    )
    return parser

def load_proposal_input(args: argparse.Namespace) -> str:
    if args.file:
        path = Path(args.file)
        if not path.exists() or not path.is_file():
            raise RuntimeError(f"File not found: {args.file}")
        return path.read_text(encoding="utf-8").strip()

    if args.stdin:
        return sys.stdin.read().strip()
    if args.proposal:
        return args.proposal.strip()
    raise RuntimeError(
        "Provide a proposal string, --file <path>, or --stdin.\n"
        'Example: python "week 2\\day 15\\proposal_reviewer.py" "I can build your FastAPI backend..."'
    )
def main() -> int:
    if not os.getenv("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY not found in environment or .env file.", file=sys.stderr)
        return 1

    parser = build_parser()
    args = parser.parse_args()

    try:
        proposal_text = load_proposal_input(args)
        if not proposal_text:
            print("Error: Proposal text cannot be empty.", file=sys.stderr)
            return 1

        client = genai.Client()
        feedback = review_proposal(client, proposal_text)
        print(f"\n{feedback}")
        return 0
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())


    


        
