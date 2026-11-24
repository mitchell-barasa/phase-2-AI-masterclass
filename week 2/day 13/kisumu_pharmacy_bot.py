import json
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()

# 15-second timeout prevents the stream from hanging indefinitely
client = genai.Client(http_options=types.HttpOptions(timeout=15000))

system_prompt = """
You are a helpful, concise staff assistant chatbot for Kisumu Pharmacy.
Use the following details to answer customer and staff inquiries consistently:

- Pharmacy Name: Kisumu Pharmacy
- Opening Hours: Monday–Saturday 8:00 AM – 8:00 PM, Sunday 10:00 AM – 4:00 PM
- Services Offered:
  1. Prescription dispensing (standard processing time: 15–20 minutes)
  2. Repeat prescription refills (requires original prescription or clinic card + national ID)
  3. Over-the-counter (OTC) medication & drug availability checks
  4. Blood pressure and blood sugar screening
  5. Pharmacist consultations & dosage guidance
  6. Maternal & child health supplements

Always remember context from earlier in the conversation. Keep answers polite, clear, and under 3 sentences.
"""

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=0.3,
    ),
)

print("Kisumu Pharmacy Assistant ready! Type 'quit' to exit and save log.\n")

while True:
    user_input = input("Staff/Customer: ")
    if user_input.lower() in ["quit", "exit"]:
        print("Goodbye!")
        break

    print("Bot: ", end="", flush=True)

    try:
        response_stream = chat.send_message_stream(user_input)
        for chunk in response_stream:
            print(chunk.text, end="", flush=True)
        print("\n")

    except errors.ServerError:
        print("\n[Server is busy (503). Please send your message again.]\n")
    except Exception:
        print("\n[Connection timed out or failed. Try sending again.]\n")

# Save the conversation log after exiting
messages = []
for msg in chat.get_history():
    messages.append({
        "role": msg.role,
        "text": msg.parts[0].text
    })

log = {
    "date": datetime.now().isoformat(),
    "messages": messages
}

filename = f"pharmacy_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, "w") as f:
    json.dump(log, f, indent=2)

print(f"Conversation saved to {filename}")