from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
import json
from datetime import datetime

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=15000))

# 1. Start a chat session with a system prompt
chat = client.chats.create(
    model="gemini-3.5-flash-lite",  # Swap to gemini-4-hydrogen or gemini-3.5-flash-lite if busy
    config=types.GenerateContentConfig(
        system_instruction=(
            "You are a helpful, concise AI assistant. "
            "Remember details the user shares earlier in the conversation."
        ),
        temperature=0.7,
    ),
)

print("Chatbot ready! Type 'quit' to exit.\n")

# 2. Conversation loop
while True:
    user_input = input("You: ")
    if user_input.lower() in ["quit", "exit"]:
        print("Goodbye!")
        break

    print("Bot: ", end="", flush=True)

    try:
        # 3. Stream the response chunk by chunk
        response_stream = chat.send_message_stream(user_input)
        for chunk in response_stream:
            print(chunk.text, end="", flush=True)
        print("\n")  # New line after the full response finishes

    except errors.ServerError:
        print("\n[Server is busy (503). Please send your message again.]\n")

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

with open("chat_log.json", "w") as f:
    json.dump(log, f, indent=2)
print("Conversation saved to chat_log.json")