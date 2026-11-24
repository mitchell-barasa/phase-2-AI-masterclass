import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

# Automatically loads GEMINI_API_KEY from your .env file
client = genai.Client()

question = input("Ask me anything: ")

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=question,
)

print("\nAnswer:", response.text)
print(
    f"Tokens used: {response.usage_metadata.prompt_token_count} in, "
    f"{response.usage_metadata.candidates_token_count} out"
)