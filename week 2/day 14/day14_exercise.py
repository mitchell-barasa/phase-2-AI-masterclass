import os
import time
import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
client = genai.Client()

# 1. Define the Weather API Tool for Kericho
def get_kericho_weather() -> dict:
    """Fetches current weather and the next 6-hour rain forecast for Kericho, Kenya.
    Call this tool ONLY when the user asks about current weather conditions or whether it is good to harvest tea today.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": "Kericho,KE",
        "appid": api_key,
        "units": "metric",
        "cnt": 2,  # Next two 3-hour intervals = 6 hours forecast
    }

    try:
        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()

        current = data["list"][0]
        next_3h = data["list"][1]

        # Check if rain is present in either of the next two 3-hour blocks (6 hours total)
        rain_now = current.get("rain", {}).get("3h", 0.0)
        rain_later = next_3h.get("rain", {}).get("3h", 0.0)
        active_rain = "rain" in current["weather"][0]["main"].lower()

        return {
            "location": "Kericho, Kenya",
            "temperature_c": current["main"]["temp"],
            "humidity_percent": current["main"]["humidity"],
            "condition": current["weather"][0]["description"],
            "active_rain": active_rain,
            "rain_next_6h_mm": round(rain_now + rain_later, 2),
        }
    except Exception as e:
        return {"error": f"Failed to fetch Kericho weather: {str(e)}"}


# 2. System Prompt with Kericho Tea Harvesting Rules
SYSTEM_PROMPT = """
You are a practical field advisor for a tea estate supervisor in Kericho, Kenya.

TOOL USAGE RULE:
- ONLY call `get_kericho_weather` when the supervisor asks about weather conditions or whether today/now is good for harvesting tea.
- Do NOT call the weather tool for general questions about tea farming rules, crew management, or greetings.

HARVESTING DECISION RULES:
- GOOD harvest conditions: No rain in the next 6 hours, temperature between 15°C and 25°C, and low humidity.
- BAD harvest conditions: Active rain or temperatures above 28°C.
- BORDERLINE conditions (e.g., high humidity or temps 25–28°C with no rain): Advise caution and give a practical recommendation.

Keep your answers concise, plain-language, and actionable for a morning field briefing.
"""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    tools=[get_kericho_weather],
    temperature=0.2,
)

MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

def ask_supervisor_agent(question: str):
    print(f"Supervisor: {question}")
    for model_name in MODELS:
        try:
            chat = client.chats.create(model=model_name, config=config)
            response = chat.send_message(question)

            # Check the chat history to verify whether the tool was triggered
            tool_used = any(
                part.function_call
                for message in chat.get_history()
                for part in message.parts
                if part.function_call
            )
            print(f"[Tool triggered: {tool_used} | Model: {model_name}]")
            print(f"Advisor: {response.text}\n" + "-" * 60)
            return
        except errors.ServerError as e:
            if e.code == 503:
                time.sleep(1)
            else:
                raise


# 3. Run the 3 Required Test Questions
if __name__ == "__main__":
    test_questions = [
        "Is today good for harvesting?",                                           # 1. Triggers weather tool
        "Remind me what temperature and rain rules make a bad harvest day?",      # 2. Does NOT trigger tool
        "If each worker plucks 25 kg of green leaf a day, what will 18 workers harvest?",  # 3. Does NOT trigger tool
    ]

    for q in test_questions:
        ask_supervisor_agent(q)