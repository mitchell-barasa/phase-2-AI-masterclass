from flask import Flask, jsonify, request

app = Flask(__name__)

egg_logs = []
next_id = 1


@app.post("/api/eggs")
def log_eggs():
    global next_id

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    shed = data.get("shed")
    date = data.get("date")
    count = data.get("count")

    if not isinstance(shed, str) or not shed.strip():
        return jsonify({"error": "'shed' is required and must be a non-empty string"}), 400

    if not isinstance(date, str) or not date.strip():
        return jsonify({"error": "'date' is required and must be a non-empty string"}), 400

    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        return jsonify({"error": "'count' must be a non-negative integer"}), 400

    record = {
        "id": next_id,
        "shed": shed.strip(),
        "date": date.strip(),
        "count": count,
    }
    next_id += 1
    egg_logs.append(record)

    return jsonify(record), 201


@app.get("/api/eggs")
def get_eggs():
    running_total = 0
    per_shed_totals = {}
    enriched_records = []

    for entry in egg_logs:
        running_total += entry["count"]
        shed_name = entry["shed"]
        per_shed_totals[shed_name] = per_shed_totals.get(shed_name, 0) + entry["count"]
        enriched_records.append({
            **entry,
            "running_total": running_total,
        })

    return jsonify({
        "records": enriched_records,
        "total_eggs": running_total,
        "per_shed_totals": per_shed_totals,
        "count": len(enriched_records),
    }), 200


if __name__ == "__main__":
    app.run(debug=True)