# 🏦 NaijaBank API
### A Nigerian Fintech Banking REST API built with FastAPI

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135+-green)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange)
![Render](https://img.shields.io/badge/Deployed-Render-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🚀 Live API
👉 **Base URL:** [https://naijabank-api.onrender.com](https://naijabank-api.onrender.com)
📖 **Swagger Docs:** [https://naijabank-api.onrender.com/docs](https://naijabank-api.onrender.com/docs)

---

## 📌 Overview
NaijaBank API simulates core banking operations for a Nigerian fintech company. Built with FastAPI and SQLAlchemy, it supports account management, fund transfers, transaction history, and real-time fraud detection — all documented with auto-generated Swagger UI.

---

## 🎯 Features
- 🏦 **Account Management** — Create, retrieve, and list customer accounts
- 💰 **Deposits & Withdrawals** — Process transactions with balance updates
- 🔄 **Fund Transfers** — Transfer between accounts with instant confirmation
- 📊 **Transaction History** — Full audit trail per account
- 🚨 **Fraud Detection** — Auto-flag suspicious transactions
- 📖 **Swagger UI** — Interactive API documentation at `/docs`

---

## 🛠️ API Endpoints

### Accounts
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/accounts/create` | Create a new account |
| GET | `/accounts/{account_number}` | Get account details |
| GET | `/accounts/{account_number}/balance` | Check balance |
| GET | `/accounts` | List all accounts |

### Transactions
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/transactions/deposit` | Deposit funds |
| POST | `/transactions/withdraw` | Withdraw funds |
| POST | `/transactions/transfer` | Transfer between accounts |
| GET | `/transactions/{account_number}` | Transaction history |

### Fraud Detection
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/transactions/flagged/all` | Get all flagged transactions |

---

## 🚨 Fraud Detection Rules
- Transactions above ₦1,000,000 are auto-flagged
- Withdrawals exceeding 90% of account balance are flagged
- Invalid transaction amounts are rejected

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core language |
| FastAPI | API framework |
| SQLAlchemy | ORM & database |
| SQLite | Database |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| Render | Cloud deployment |

---

## ⚙️ Local Installation

```bash
# Clone the repository
git clone https://github.com/Santandave961/naijabank-api.git
cd naijabank-api

# Install dependencies
pip install -r requirements.txt

# Run the API
uvicorn main:app --reload
```

Then open: **http://127.0.0.1:8000/docs**

---

## 📁 Project Structure
```
naijabank-api/
├── main.py             # FastAPI application
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## 🇳🇬 Built For Nigerian Fintech
This project demonstrates backend engineering skills relevant to Nigerian fintech companies like Interswitch, Flutterwave, Kuda, and Moniepoint — where REST APIs power core banking, payments, and fraud prevention systems.

---

## 👨‍💻 Author
**Okparaji Wisdom**
- GitHub: [@Santandave961](https://github.com/Santandave961)
- Live API: [https://naijabank-api.onrender.com](https://naijabank-api.onrender.com)

---

## 📄 License
MIT License — free to use and modify.

