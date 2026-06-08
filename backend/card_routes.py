"""
Card routes: view card details and get card image.
"""

import os
from flask import Blueprint, jsonify, session, request, current_app, send_file
from database.db import get_db

card_bp = Blueprint("card", __name__)


@card_bp.route("/my-card", methods=["GET"])
def get_my_card():
    user_id = session.get("user_id") or request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    db = get_db(current_app.config["DATABASE"])
    try:
        card = db.execute(
            "SELECT * FROM cards WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (int(user_id),)
        ).fetchone()

        if not card:
            return jsonify({"error": "No card found for this user"}), 404

        masked_number = "**** **** **** " + card["card_number"].replace(" ", "")[-4:]

        return jsonify({
            "card_id": card["id"],
            "cardholder_name": card["cardholder_name"],
            "card_number_masked": masked_number,
            "card_number_full": card["card_number"],   # visible in prototype only
            "expiry": f"{card['expiry_month']}/{card['expiry_year']}",
            "cvv": card["cvv"],
            "card_image_url": f"/api/card/image/{card['id']}",
            "issued_date": card["created_at"][:10]
        })
    finally:
        db.close()


@card_bp.route("/image/<int:card_id>", methods=["GET"])
def get_card_image(card_id):
    db = get_db(current_app.config["DATABASE"])
    try:
        card = db.execute("SELECT card_image_path FROM cards WHERE id = ?", (card_id,)).fetchone()
        if not card or not card["card_image_path"]:
            return jsonify({"error": "Card image not found"}), 404

        img_path = card["card_image_path"]
        if not os.path.exists(img_path):
            return jsonify({"error": "Card image file missing"}), 404

        return send_file(img_path, mimetype="image/png")
    finally:
        db.close()
