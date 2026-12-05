from flask import Flask, jsonify, request
app = Flask(__name__)

orders = [
    {"id": 1, "customer": "Hassan Traders", "product": "maize flour", "qty": 50, "status": "pending"},
    {"id": 2, "customer": "Otieno Wholesale", "product": "rice", "qty": 30, "status": "delivered"}
]
next_id = 3
@app.route("/api/orders", methods=["GET"])
def get_orders():
    return jsonify(orders)

@app.route("/api/orders", methods=["POST"])
def create_order():
    global next_id

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    customer = data.get("customer")
    product = data.get("product")
    if not isinstance(customer, str) or not customer.strip() or not isinstance(product, str) or not product.strip():
        return jsonify({"error": "'customer' and 'product' are required non-empty strings"}), 400

    qty = data.get("qty", 1)
    if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
        return jsonify({"error": "'qty' must be a positive integer"}), 400

    new_order = {
        "id": next_id,
        "customer": customer.strip(),
        "product": product.strip(),
        "qty": qty,
        "status": "pending",
    }
    next_id += 1
    orders.append(new_order)

    return jsonify(new_order), 201
    
if __name__ == "__main__":
    app.run(debug=True)

