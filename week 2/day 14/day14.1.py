import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time
from google.genai import errors

load_dotenv()
client = genai.Client()

# 1. Define the actual Python function (the "Tool")
def check_medication_stock(medication_name: str) -> dict:
    """Checks the current stock availability and price in KES for a medication.
    
    Args:
        medication_name: The name of the medicine to look up.
    """
    # Simulated local database
    inventory = {
        "paracetamol": {"available": True, "price_kes": 100, "packs_left": 24},
        "amoxicillin": {"available": True, "price_kes": 450, "packs_left": 8},
        "cetirizine": {"available": False, "price_kes": 200, "packs_left": 0},
    }
    item = inventory.get(medication_name.lower())
    if item:
        return item
    return {"error": f"{medication_name} not found in catalog."}

# 2. Configure the model with the tool
config = types.GenerateContentConfig(
    system_instruction="You are a helpful pharmacy assistant. Use your tools to check real stock before answering.",
    tools=[check_medication_stock],  # Pass the function directly
    temperature=0.2,
)

MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

user_prompt = "Do you have amoxicillin in stock, and how much is it?"
print(f"User: {user_prompt}\n")

for model_name in MODELS:
    try:
        chat = client.chats.create(model=model_name, config=config)
        response = chat.send_message(user_prompt)
        print(f"[{model_name}] Agent: {response.text}")
        break
    except errors.ServerError as e:
        if e.code == 503:
            print(f"{model_name} is busy (503). Switching to next model...")
            time.sleep(1)
        else:
            raise