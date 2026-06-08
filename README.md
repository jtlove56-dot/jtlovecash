# 💳 Jt Love Cash (Jt Bank)
### Educational Digital Wallet Prototype

> ⚠️ **DISCLAIMER:** This is a fictional, offline educational prototype.  
> No real money is moved. No real banking systems are connected.  
> For demonstration and learning purposes only.

---

## 🏗️ Project Structure

```
jtlovecash/
├── app.py                        # Main Flask application
├── requirements.txt              # Python dependencies
├── seed.py                       # Demo data seeder
│
├── backend/
│   ├── __init__.py
│   ├── routes.py                 # Blueprint registry
│   ├── auth.py                   # Register / Login / Logout
│   ├── user_routes.py            # Profile & user search
│   ├── transaction_routes.py     # Send, deposit, history
│   └── card_routes.py            # Card details & image
│
├── card_generator/
│   ├── __init__.py
│   └── generator.py              # PIL-based card image generator
│
├── database/
│   ├── __init__.py
│   ├── db.py                     # SQLite init + schema
│   └── jtbank.db                 # Created on first run
│
└── frontend/
    ├── templates/
    │   ├── base.html
    │   ├── index.html            # Login / Register
    │   ├── dashboard.html
    │   ├── send.html
    │   ├── history.html
    │   └── card.html
    └── static/
        ├── css/main.css
        ├── js/
        │   ├── api.js
        │   └── app.js
        └── images/cards/         # Generated card images
```

---

## ⚙️ Setup & Run

### Prerequisites
- Python 3.9+
- pip

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Seed demo data
```bash
python seed.py
```
This creates 4 demo users and sample transactions.  
**Demo login:** `username: jordan` / `password: password123`

### 3. Start the server
```bash
python app.py
```

### 4. Open in browser
```
http://127.0.0.1:5000
```

---

## 🗄️ Database Schema

### `users`
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | Auto |
| username | TEXT UNIQUE | Lowercase |
| email | TEXT UNIQUE | |
| password_hash | TEXT | SHA-256 hashed |
| full_name | TEXT | |
| balance | REAL | Default $1,000 |
| avatar_initials | TEXT | e.g. "JT" |
| created_at | TEXT | |

### `cards`
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | Auto |
| user_id | INTEGER FK | → users |
| card_number | TEXT | Fictional 16-digit |
| cardholder_name | TEXT | UPPERCASE |
| expiry_month | TEXT | MM |
| expiry_year | TEXT | YY |
| cvv | TEXT | 3-digit |
| card_image_path | TEXT | PNG file path |

### `transactions`
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | Auto |
| sender_id | INTEGER FK | → users |
| receiver_id | INTEGER FK | → users |
| amount | REAL | |
| note | TEXT | Optional memo |
| transaction_type | TEXT | send / deposit |
| status | TEXT | completed |
| reference_id | TEXT UNIQUE | 16-char hex ID |
| created_at | TEXT | |

---

## 🌐 API Reference

### Auth
```
POST /api/auth/register    { username, email, password, full_name }
POST /api/auth/login       { username, password }
POST /api/auth/logout
```

### User
```
GET /api/user/profile?user_id=1
GET /api/user/search?q=jordan
GET /api/user/all
```

### Transactions
```
POST /api/transactions/send      { sender_id, to_username, amount, note }
POST /api/transactions/deposit   { user_id, amount }
GET  /api/transactions/history?user_id=1&limit=20
GET  /api/transactions/<ref_id>
```

### Card
```
GET /api/card/my-card?user_id=1
GET /api/card/image/<card_id>
```

---

## 🎨 Theme
- Primary: `#FF0000` (Red)
- Background: `#0F0F0F` (Near black)
- Surface: `#1A1A1A`
- Font: Inter

---

## 📋 Example API Calls (curl)

**Register:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@test.com","password":"pass123","full_name":"Test User"}'
```

**Login:**
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{"username":"jordan","password":"password123"}'
```

**Send money:**
```bash
curl -X POST http://localhost:5000/api/transactions/send \
  -H "Content-Type: application/json" \
  -d '{"sender_id":1,"to_username":"alex","amount":50.00,"note":"Lunch"}'
```

**Get history:**
```bash
curl "http://localhost:5000/api/transactions/history?user_id=1"
```

---

*Built as an educational prototype by Jt Love Cash / Jt Bank.*
