"""
seed.py — Populate the database with demo users and transactions.
Run: python seed.py
"""
import hashlib
import random
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from database.db import init_db, get_db
from card_generator.generator import generate_card_image

DB_PATH = "database/jtbank.db"

def hash_pw(pw):
    return hashlib.sha256(f"jtbank_salt_2024{pw}".encode()).hexdigest()

def seed():
    init_db(DB_PATH)
    db = get_db(DB_PATH)

    users = [
        ("Jordan Taylor",  "jordan",  "jordan@jtbank.com",  "password123", 5000.00),
        ("Alex Rivera",    "alex",    "alex@jtbank.com",    "password123", 3200.00),
        ("Sam Washington", "sam",     "sam@jtbank.com",     "password123", 1800.00),
        ("Morgan Lee",     "morgan",  "morgan@jtbank.com",  "password123", 9500.00),
    ]

    user_ids = []
    for full_name, username, email, pw, balance in users:
        existing = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        if existing:
            user_ids.append(existing["id"])
            print(f"  [skip] User @{username} already exists")
            continue

        initials = f"{full_name.split()[0][0]}{full_name.split()[-1][0]}".upper()
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash, full_name, avatar_initials, balance) VALUES (?,?,?,?,?,?)",
            (username, email, hash_pw(pw), full_name, initials, balance)
        )
        uid = cur.lastrowid
        user_ids.append(uid)

        import datetime
        now = datetime.datetime.now()
        exp_month = f"{random.randint(1,12):02d}"
        exp_year = str(now.year + random.randint(3, 7))[-2:]
        prefix = "4729"
        mid = "".join([str(random.randint(0,9)) for _ in range(8)])
        last4 = "".join([str(random.randint(0,9)) for _ in range(4)])
        card_number = f"{prefix} {mid[:4]} {mid[4:]} {last4}"
        cvv = str(random.randint(100, 999))

        card_image_path = generate_card_image(full_name, card_number, exp_month, exp_year, uid)
        db.execute(
            "INSERT INTO cards (user_id, card_number, cardholder_name, expiry_month, expiry_year, cvv, card_image_path) VALUES (?,?,?,?,?,?,?)",
            (uid, card_number, full_name.upper(), exp_month, exp_year, cvv, card_image_path)
        )
        print(f"  [+] Created user @{username} (id={uid})")

    db.commit()

    # Seed some transactions
    if len(user_ids) >= 2:
        txn_data = [
            (user_ids[0], user_ids[1], 150.00, "Dinner last night"),
            (user_ids[1], user_ids[0],  50.00, "Half of gas"),
            (user_ids[0], user_ids[2], 200.00, "Concert tickets"),
            (user_ids[2], user_ids[3],  75.50, "Coffee & snacks"),
            (user_ids[3], user_ids[0], 320.00, "Rent split"),
        ]
        for sid, rid, amt, note in txn_data:
            ref = str(uuid.uuid4()).replace("-","")[:16].upper()
            existing = db.execute("SELECT id FROM transactions WHERE reference_id=?", (ref,)).fetchone()
            if not existing:
                db.execute(
                    "INSERT INTO transactions (sender_id, receiver_id, amount, note, transaction_type, status, reference_id) VALUES (?,?,?,?,'send','completed',?)",
                    (sid, rid, amt, note, ref)
                )
                db.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (amt, sid))
                db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amt, rid))
                print(f"  [txn] ${amt:.2f} from user {sid} → user {rid}")

        db.commit()

    db.close()
    print("\n✅ Seed complete!")
    print("Demo login: username=jordan  password=password123")

if __name__ == "__main__":
    seed()
