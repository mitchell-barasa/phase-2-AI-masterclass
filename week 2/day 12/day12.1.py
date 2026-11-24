import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time
from google.genai import errors

load_dotenv()

client = genai.Client()
try:
    response = client.models.generate_content(
    model ="gemini-4-hydrogen",
    contents = "How much is fare to Nairobi?",
    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a concise assistant for a Matatu SACCO in Thika."
            "Answer in 1-2 sentences. Fare from Thika to Nairobi CBD is KES 100."
        ),
        temperature=0.2 #lower temperature = more predictable, less creative
     )
    )
    print(response.text)
except errors.ServerError as e:
    print("Server is very busy (503). Try again later:", e)
