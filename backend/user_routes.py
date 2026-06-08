"""
User profile and lookup routes.
"""

from flask import Blueprint, request, jsonify, session, current_app
from database.db import get_db

user_bp = Blueprint("user", __name__)


def require_login():
    user_id = session.get("user_id") or request.headers.get("X-User-Id")
    if not user_id:
        return None, jsonify({"error": "Authentication required"}), 401
    return int(user_id), None, None


@user_bp.route("/profile", methods=["GET"])
def get_profile():
    user_id = session.get("user_id") or request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    db = get_db(current_app.config["DATABASE"])
    try:
        user = db.execute(
            "SELECT id, username, email, full_name, balance, avatar_initials, created_at FROM users WHERE id = ?",
            (int(user_id),)
        ).fetchone()

        if not user:
            return jsonify({"error": "User not found"}), 404

        return jsonify({
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "full_name": user["full_name"],
            "balance": round(user["balance"], 2),
            "avatar_initials": user["avatar_initials"],
            "member_since": user["created_at"][:10]
        })
    finally:
        db.close()


@user_bp.route("/search", methods=["GET"])
def search_user():
    query = request.args.get("q", "").strip().lower()
    if not query or len(query) < 2:
        return jsonify({"error": "Search query too short"}), 400

    db = get_db(current_app.config["DATABASE"])
    try:
        users = db.execute(
            """SELECT id, username, full_name, avatar_initials FROM users
               WHERE username LIKE ? OR full_name LIKE ?
               LIMIT 10""",
            (f"%{query}%", f"%{query}%")
        ).fetchall()

        return jsonify([{
            "id": u["id"],
            "username": u["username"],
            "full_name": u["full_name"],
            "avatar_initials": u["avatar_initials"]
        } for u in users])
    finally:
        db.close()


@user_bp.route("/all", methods=["GET"])
def get_all_users():
    """Return all users (for demo/testing purposes)."""
    db = get_db(current_app.config["DATABASE"])
    try:
        users = db.execute(
            "SELECT id, username, full_name, avatar_initials FROM users ORDER BY created_at DESC"
        ).fetchall()
        return jsonify([dict(u) for u in users])
    finally:
        db.close()
