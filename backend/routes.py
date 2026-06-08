"""
Route registrations — imports all blueprints for app.py.
"""

from backend.auth import auth_bp
from backend.user_routes import user_bp
from backend.transaction_routes import transaction_bp
from backend.card_routes import card_bp

__all__ = ["auth_bp", "user_bp", "transaction_bp", "card_bp"]
