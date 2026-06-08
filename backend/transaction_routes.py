"""
Transaction routes: send money, receive (deposit), and history.
⚠️  No real money is moved — this is an educational prototype.
"""

import uuid
from flask import Blueprint, request, jsonify, session, current_app
from database.db import get_db

transaction_bp = Blueprint("transactions", __name__)


@transaction_bp.route("/send", methods=["POST"])
def send_money():
    data = request.get_json()
    sender_id = session.get("user_id") or data.get("sender_id")
    if not sender_id:
        return jsonify({"error": "Authentication required"}), 401

    sender_id = int(sender_id)
    receiver_username = data.get("to_username", "").strip().lower()
    amount = data.get("amount")
    note = data.get("note", "")

    # Validations
    if not receiver_username:
        return jsonify({"error": "Recipient username is required"}), 400
    if not amount or float(amount) <= 0:
        return jsonify({"error": "Amount must be greater than $0.00"}), 400
    if float(amount) > 10000:
        return jsonify({"error": "Cannot send more than $10,000 at once"}), 400

    amount = round(float(amount), 2)
    db = get_db(current_app.config["DATABASE"])

    try:
        sender = db.execute("SELECT * FROM users WHERE id = ?", (sender_id,)).fetchone()
        if not sender:
            return jsonify({"error": "Sender not found"}), 404
        if sender["username"] == receiver_username:
            return jsonify({"error": "You cannot send money to yourself"}), 400
        if sender["balance"] < amount:
            return jsonify({"error": f"Insufficient balance. Your balance: ${sender['balance']:.2f}"}), 400

        receiver = db.execute(
            "SELECT * FROM users WHERE username = ?", (receiver_username,)
        ).fetchone()
        if not receiver:
            return jsonify({"error": f"User '@{receiver_username}' not found"}), 404

        ref_id = str(uuid.uuid4()).replace("-", "")[:16].upper()

        # Update balances
        db.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (amount, sender_id))
        db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, receiver["id"]))

        # Record transaction
        db.execute(
            """INSERT INTO transactions (sender_id, receiver_id, amount, note, transaction_type, status, reference_id)
               VALUES (?, ?, ?, ?, 'send', 'completed', ?)""",
            (sender_id, receiver["id"], amount, note, ref_id)
        )
        db.commit()

        new_balance = db.execute("SELECT balance FROM users WHERE id = ?", (sender_id,)).fetchone()["balance"]

        return jsonify({
            "message": f"✅ ${amount:.2f} sent to @{receiver_username} successfully!",
            "reference_id": ref_id,
            "amount": amount,
            "to": receiver_username,
            "note": note,
            "new_balance": round(new_balance, 2)
        }), 200

    finally:
        db.close()


@transaction_bp.route("/deposit", methods=["POST"])
def deposit():
    """Simulate receiving/depositing fake funds."""
    data = request.get_json()
    user_id = session.get("user_id") or data.get("user_id")
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    amount = data.get("amount")
    if not amount or float(amount) <= 0:
        return jsonify({"error": "Amount must be positive"}), 400
    if float(amount) > 5000:
        return jsonify({"error": "Max deposit is $5,000 at once"}), 400

    amount = round(float(amount), 2)
    ref_id = str(uuid.uuid4()).replace("-", "")[:16].upper()
    db = get_db(current_app.config["DATABASE"])

    try:
        db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, int(user_id)))
        db.execute(
            """INSERT INTO transactions (sender_id, receiver_id, amount, note, transaction_type, status, reference_id)
               VALUES (NULL, ?, ?, 'Simulated deposit', 'deposit', 'completed', ?)""",
            (int(user_id), amount, ref_id)
        )
        db.commit()
        new_balance = db.execute("SELECT balance FROM users WHERE id = ?", (int(user_id),)).fetchone()["balance"]

        return jsonify({
            "message": f"💰 ${amount:.2f} deposited successfully!",
            "reference_id": ref_id,
            "new_balance": round(new_balance, 2)
        }), 200
    finally:
        db.close()


@transaction_bp.route("/history", methods=["GET"])
def get_history():
    user_id = session.get("user_id") or request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    user_id = int(user_id)
    limit = min(int(request.args.get("limit", 20)), 100)
    db = get_db(current_app.config["DATABASE"])

    try:
        rows = db.execute(
            """SELECT t.*,
                      s.username AS sender_username,   s.full_name AS sender_name,
                      r.username AS receiver_username, r.full_name AS receiver_name
               FROM transactions t
               LEFT JOIN users s ON t.sender_id = s.id
               LEFT JOIN users r ON t.receiver_id = r.id
               WHERE t.sender_id = ? OR t.receiver_id = ?
               ORDER BY t.created_at DESC
               LIMIT ?""",
            (user_id, user_id, limit)
        ).fetchall()

        txns = []
        for row in rows:
            direction = "credit" if row["receiver_id"] == user_id else "debit"
            if row["transaction_type"] == "deposit":
                direction = "credit"

            txns.append({
                "id": row["id"],
                "reference_id": row["reference_id"],
                "type": row["transaction_type"],
                "direction": direction,
                "amount": row["amount"],
                "note": row["note"],
                "status": row["status"],
                "sender": row["sender_username"],
                "receiver": row["receiver_username"],
                "date": row["created_at"]
            })

        return jsonify(txns)
    finally:
        db.close()


@transaction_bp.route("/<ref_id>", methods=["GET"])
def get_transaction(ref_id):
    db = get_db(current_app.config["DATABASE"])
    try:
        row = db.execute(
            """SELECT t.*, s.username AS sender_username, r.username AS receiver_username
               FROM transactions t
               LEFT JOIN users s ON t.sender_id = s.id
               LEFT JOIN users r ON t.receiver_id = r.id
               WHERE t.reference_id = ?""",
            (ref_id.upper(),)
        ).fetchone()

        if not row:
            return jsonify({"error": "Transaction not found"}), 404

        return jsonify(dict(row))
    finally:
        db.close()
