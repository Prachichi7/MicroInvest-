# backend.py
from flask import Flask, request, jsonify
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.route("/", methods=["GET"])
def index():
    return "<h3>MicroInvest+ backend running. POST /roundup_payment to create a mock payment.</h3>"

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/roundup_payment", methods=["POST"])
def roundup_payment():
    data = request.get_json(force=True, silent=True)
    app.logger.info("Payload received: %s", data)
    if not data or 'user_id' not in data or 'amount' not in data:
        return jsonify({"status": "error", "message": "user_id and amount required"}), 400

    user_id = data.get('user_id')
    amount = data.get('amount')
    try:
        amount = float(amount)
    except Exception:
        return jsonify({"status":"error","message":"invalid amount"}), 400

    # Simulate success
    response = {
        "status": "success",
        "user_id": user_id,
        "amount_saved": amount,
        "message": f"₹{amount} successfully added to your Smart Portfolio 💰"
    }
    app.logger.info("Responding: %s", response)
    return jsonify(response), 201

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
