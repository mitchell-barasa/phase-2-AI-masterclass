import json
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel

load_dotenv()
client = genai.Client()


class PropertyInquiry(BaseModel):
    property_type: str | None   # e.g., "house", "bedsitter", "apartment"
    bedrooms: int | None        # e.g., 3 (use 0 or None for bedsitter)
    location: str | None        # e.g., "Kileleshwa", "Westlands"
    budget_kes: int | None      # e.g., 80000 (convert "80k" to 80000)
    rental_or_sale: str | None  # "rental" or "sale"


test_inquiries = [
    "I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month",
    "Do you have any bedsitters near Westlands under 20k?",
    "Hi, I need a 2-bedroom apartment for sale in Kilimani."  # Missing budget_kes
]

models_to_try = ["gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite"]

system_prompt = (
    "You are a data-extraction assistant for a real estate agent in Nairobi, Kenya. "
    "Extract property_type, bedrooms, location, budget_kes (convert shorthand like '80k' to 80000), "
    "and rental_or_sale ('rental' or 'sale') from the WhatsApp inquiry. "
    "If any field is not mentioned in the message, return null for that field."
)

for i, message in enumerate(test_inquiries, start=1):
    print(f"\n--- Inquiry {i} ---")
    print(f"Raw Message: {message}")

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=message,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=PropertyInquiry,
                    temperature=0.1,
                ),
            )

            
            data = json.loads(response.text)

            
            print(f"Property Type : {data.get('property_type')}")
            print(f"Bedrooms      : {data.get('bedrooms')}")
            print(f"Location      : {data.get('location')}")
            print(f"Budget (KES)  : {data.get('budget_kes')}")
            print(f"Rental/Sale   : {data.get('rental_or_sale')}")
            break

        except errors.ServerError:
            print(f"{model_name} is busy (503), trying next model...")