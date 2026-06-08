"""
Authentication routes: register, login, logout.
"""

import hashlib
import secrets
from flask import Blueprint, request, jsonify, session, current_app
from database.db import get_db
from card_generator.generator import generate_card_image

auth_bp = Blueprint("auth", __name__)


def hash_password(password: str) -> str:
    salt = "jtbank_salt_2024"
    return hashlib.sha256(f"{salt}{password}".encode()).hexdigest()


def get_initials(full_name: str) -> str:
    parts = full_name.strip().split()
    if len(parts) >= 2:
        return f"{parts[0][0]}{parts[-1][0]}".upper()
    return full_name[:2].upper()


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    required = ["username", "email", "password", "full_name"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    db = get_db(current_app.config["DATABASE"])
    try:
        initials = get_initials(data["full_name"])
        cursor = db.execute(
            """INSERT INTO users (username, email, password_hash, full_name, avatar_initials, balance)
               VALUES (?, ?, ?, ?, ?, 1000.00)""",
            (data["username"].lower(), data["email"].lower(),
             hash_password(data["password"]), data["full_name"], initials)
        )
        user_id = cursor.lastrowid
        db.commit()

        # Auto-generate a debit card for the new user
        _create_card_for_user(db, user_id, data["full_name"], current_app.config["DATABASE"])

        return jsonify({
            "message": "Account created successfully! Welcome to Jt Bank.",
            "user_id": user_id,
            "starting_balance": 1000.00
        }), 201

    except Exception as e:
        if "UNIQUE constraint" in str(e):
            return jsonify({"error": "Username or email already exists"}), 409
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data.get("username") or not data.get("password"):
        return jsonify({"error": "Username and password required"}), 400

    db = get_db(current_app.config["DATABASE"])
    try:
        user = db.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (data["username"].lower(), hash_password(data["password"]))
        ).fetchone()

        if not user:
            return jsonify({"error": "Invalid username or password"}), 401

        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return jsonify({
            "message": f"Welcome back, {user['full_name']}!",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "full_name": user["full_name"],
                "email": user["email"],
                "balance": user["balance"],
                "avatar_initials": user["avatar_initials"],
            }
        }), 200
    finally:
        db.close()


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200


def _create_card_for_user(db, user_id: int, full_name: str, db_path: str):
    """Generate a card number and image for a new user."""
    import random
    prefix = "4729"  # Fictional Jt Bank prefix
    mid = "".join([str(random.randint(0, 9)) for _ in range(8)])
    last4 = "".join([str(random.randint(0, 9)) for _ in range(4)])
    card_number = f"{prefix} {mid[:4]} {mid[4:]} {last4}"

    import datetime
    now = datetime.datetime.now()
    exp_month = f"{random.randint(1,12):02d}"
    exp_year = str(now.year + random.randint(3, 7))[-2:]
    cvv = str(random.randint(100, 999))

    card_image_path = generate_card_image(
        full_name=full_name,
        card_number=card_number,
        exp_month=exp_month,
        exp_year=exp_year,
        user_id=user_id
    )

    db.execute(
        """INSERT INTO cards (user_id, card_number, cardholder_name, expiry_month, expiry_year, cvv, card_image_path)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, card_number, full_name.upper(), exp_month, exp_year, cvv, card_image_path)
    )
    db.commit()
