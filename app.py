"""
Jt Love Cash (Jt Bank) - Educational Digital Wallet Prototype
=============================================================
NOT a real banking app. For educational/demonstration purposes only.
No real money is moved. No real banking systems are connected.
"""

from flask import Flask
from flask_cors import CORS
from database.db import init_db
from backend.routes import auth_bp, user_bp, transaction_bp, card_bp

app = Flask(__name__, template_folder="frontend/templates", static_folder="frontend/static")
app.config["SECRET_KEY"] = "jtlovecash-educational-secret-key-2024"
app.config["DATABASE"] = "database/jtbank.db"

CORS(app)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(user_bp, url_prefix="/api/user")
app.register_blueprint(transaction_bp, url_prefix="/api/transactions")
app.register_blueprint(card_bp, url_prefix="/api/card")

# Serve frontend
from flask import render_template

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/send")
def send_money():
    return render_template("send.html")

@app.route("/history")
def history():
    return render_template("history.html")

@app.route("/card")
def card_page():
    return render_template("card.html")

if __name__ == "__main__":
    init_db(app.config["DATABASE"])
    print("=" * 50)
    print("  Jt Love Cash (Jt Bank) - Educational Prototype")
    print("  Running at: http://127.0.0.1:5000")
    print("  ⚠️  No real money. Educational use only.")
    print("=" * 50)
    app.run(debug=True, port=5000)
