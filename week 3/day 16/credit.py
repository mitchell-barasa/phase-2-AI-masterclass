from flask import Flask, jsonify, request

app = Flask(__name__)

balances = {
    "kamau": 14500,
    "wanjiku": 8200,
    "omondi": 23000,
    "chebet": 5400,
    "mwangi": 19750,
    "mutua": 3100,
}


@app.route("/")
def home():
  return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Eldoret Hardware Credit Ledger</title>
    </head>
    <body>
        <h1>Eldoret Hardware &amp; Building Supplies</h1>
        <p>Check customer credit balance:</p>
        <form action="/api/balance" method="get">
            <label for="name">Customer Name:</label>
            <input type="text" id="name" name="name" placeholder="e.g. Kamau" required>
            <button type="submit">Check Balance</button>
        </form>
    </body>
    </html>
    """


@app.route("/api/balance")
def get_balance():
  raw_name = request.args.get("name", "").strip()
  if not raw_name:
    return jsonify({"error": "Please provide a 'name' query parameter."}), 400

  lookup_key = raw_name.lower()
  if lookup_key in balances:
    return jsonify({
        "customer": lookup_key.title(),
        "balance": balances[lookup_key],
        "currency": "KES",
    })

  return (
      jsonify({"error": f"Customer '{raw_name}' not found in ledger."}),
      404,
  )


if __name__ == "__main__":
  app.run(debug=True)