import json
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel

load_dotenv()
client = genai.Client()

class SaccoInquiry(BaseModel):
    category: str
    route: str
    fare_kes: int | None
    reply_to_customer: str

customer_message = "Hi, how much is fare from Thika to Nairobi CBD right now?"
models_to_try = ["gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
for model_name in models_to_try:
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=customer_message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are an assistant for a matatu SACCO in Thika."
                    "Fare from Thika to Nairobi CBD is KES 100."
                    "Clasify the message, extract the route and fare if applicable,"
                    "and write a 1-sentence polite reply."
                ),
                response_mime_type="application/json",
                response_schema=SaccoInquiry,
                temperature=0.2,
            ),        
        )
        data = json.loads(response.text)
        print(f"Success with {model_name}")
        print(json.dumps(data, indent=2))
        print("\nCustomer Reply:", data["reply_to_customer"])
        break
    except errors.ServerError:
        print(f"{model_name} is busy (503), trying next model...")