import time
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
client = genai.Client()

# --- Databases ---
inventory = {
    "maize flour": 120,
    "wheat flour": 85,
    "rice": 200,
    "sugar": 0,
    "cooking oil": 45,
}

prices = {
    "maize flour": 2800,
    "wheat flour": 3200,
    "rice": 4500,
}

# --- Tool 1: Stock Lookup ---
def get_stock_level(product_name: str) -> str:
    """Get the current stock quantity for a product at Kamau's shop.

    Args:
        product_name: The name of the product to check.
    """
    product = product_name.lower()
    if product in inventory:
        qty = inventory[product]
        if qty == 0:
            return f"{product_name} is currently out of stock."
        return f"{product_name}: {qty} bags in stock."
    return f"Product '{product_name}' not found in the system."

# --- Tool 2: Price Lookup (Step 5) ---
def get_price(product_name: str) -> str:
    """Get the price per bag in KES for a product at Kamau's shop.

    Args:
        product_name: The name of the product to check the price for.
    """
    p = product_name.lower()
    if p in prices:
        return f"{product_name}: KES {prices[p]:,} per bag"
    return f"Price not found for '{product_name}'"

# Map function names to actual Python functions for dynamic execution
available_tools = {
    "get_stock_level": get_stock_level,
    "get_price": get_price,
}

# Pass BOTH functions into tools=[] and disable auto-execution so we can inspect them
config = types.GenerateContentConfig(
    tools=[get_stock_level, get_price],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
user_prompt = "How much does a bag of rice cost and how many do we have?"
print(f"User: {user_prompt}\n")

for model_name in MODELS:
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=config,
        )

        if response.function_calls:
            # Loop through ALL function calls returned by the model
            for tool_call in response.function_calls:
                fn_name = tool_call.name
                fn_input = tool_call.args

                # Look up and run the matching Python function
                func_to_run = available_tools[fn_name]
                result = func_to_run(**fn_input)

                print(f"Function called: {fn_name}({fn_input})")
                print(f"Result: {result}\n")
        else:
            print(response.text)
        break

    except errors.ServerError as e:
        if e.code == 503:
            print(f"{model_name} busy (503), switching...")
            time.sleep(1)
        else:
            raise