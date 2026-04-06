from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, String, Float, DateTime, Boolean, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
import uuid
import random

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────
DATABASE_URL = "sqlite:///./naijabank.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─────────────────────────────────────────────
# DATABASE MODELS
# ─────────────────────────────────────────────
class AccountDB(Base):
    __tablename__ = "accounts"
    id = Column(String, primary_key=True, index=True)
    account_number = Column(String, unique=True, index=True)
    full_name = Column(String)
    email = Column(String, unique=True)
    phone = Column(String)
    balance = Column(Float, default=0.0)
    account_type = Column(String, default="savings")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class TransactionDB(Base):
    __tablename__ = "transactions"
    id = Column(String, primary_key=True, index=True)
    account_id = Column(String)
    transaction_type = Column(String)
    amount = Column(Float)
    balance_after = Column(Float)
    description = Column(String)
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(bind=engine)


# ─────────────────────────────────────────────
# PYDANTIC SCHEMAS
# ─────────────────────────────────────────────
class AccountCreate(BaseModel):
    full_name: str = Field(..., example="Okparaji Wisdom")
    email: str = Field(..., example="wisdom@email.com")
    phone: str = Field(..., example="08012345678")
    account_type: str = Field(default="savings", example="savings")
    initial_deposit: float = Field(default=0.0, example=5000.0)


class AccountResponse(BaseModel):
    id: str
    account_number: str
    full_name: str
    email: str
    phone: str
    balance: float
    account_type: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DepositRequest(BaseModel):
    account_number: str = Field(..., example="9012345678")
    amount: float = Field(..., example=10000.0)
    description: str = Field(default="Deposit", example="Salary payment")


class WithdrawRequest(BaseModel):
    account_number: str = Field(..., example="9012345678")
    amount: float = Field(..., example=5000.0)
    description: str = Field(default="Withdrawal", example="ATM withdrawal")


class TransferRequest(BaseModel):
    from_account: str = Field(..., example="9012345678")
    to_account: str = Field(..., example="9087654321")
    amount: float = Field(..., example=2000.0)
    description: str = Field(default="Transfer", example="Send money")


class TransactionResponse(BaseModel):
    id: str
    account_id: str
    transaction_type: str
    amount: float
    balance_after: float
    description: str
    is_flagged: bool
    flag_reason: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# APP SETUP
# ─────────────────────────────────────────────
app = FastAPI(
    title="🏦 NaijaBank API",
    description="A Nigerian Fintech Banking REST API built with FastAPI — simulating core banking operations with fraud detection.",
    version="1.0.0",
    contact={"name": "Okparaji Wisdom", "url": "https://github.com/Santandave961"}
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_account_number():
    return "90" + str(random.randint(10000000, 99999999))


def detect_fraud(amount: float, transaction_type: str, current_balance: float):
    """Simple fraud detection rules."""
    if amount > 1_000_000:
        return True, "Transaction amount exceeds ₦1,000,000 limit"
    if transaction_type == "withdrawal" and amount > current_balance * 0.9:
        return True, "Withdrawal exceeds 90% of account balance"
    if amount <= 0:
        return True, "Invalid transaction amount"
    return False, None


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "🏦 Welcome to NaijaBank API",
        "version": "1.0.0",
        "docs": "/docs",
        "built_by": "Okparaji Wisdom 🇳🇬"
    }


# ── ACCOUNTS ──
@app.post("/accounts/create", response_model=AccountResponse, tags=["Accounts"])
def create_account(account: AccountCreate, db: Session = Depends(get_db)):
    """Create a new bank account."""
    existing = db.query(AccountDB).filter(AccountDB.email == account.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_account = AccountDB(
        id=str(uuid.uuid4()),
        account_number=generate_account_number(),
        full_name=account.full_name,
        email=account.email,
        phone=account.phone,
        account_type=account.account_type,
        balance=account.initial_deposit
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)

    if account.initial_deposit > 0:
        txn = TransactionDB(
            id=str(uuid.uuid4()),
            account_id=new_account.id,
            transaction_type="deposit",
            amount=account.initial_deposit,
            balance_after=account.initial_deposit,
            description="Initial deposit"
        )
        db.add(txn)
        db.commit()

    return new_account


@app.get("/accounts/{account_number}", response_model=AccountResponse, tags=["Accounts"])
def get_account(account_number: str, db: Session = Depends(get_db)):
    """Get account details by account number."""
    account = db.query(AccountDB).filter(AccountDB.account_number == account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@app.get("/accounts/{account_number}/balance", tags=["Accounts"])
def get_balance(account_number: str, db: Session = Depends(get_db)):
    """Check account balance."""
    account = db.query(AccountDB).filter(AccountDB.account_number == account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return {
        "account_number": account.account_number,
        "full_name": account.full_name,
        "balance": f"₦{account.balance:,.2f}",
        "account_type": account.account_type
    }


@app.get("/accounts", response_model=List[AccountResponse], tags=["Accounts"])
def list_accounts(db: Session = Depends(get_db)):
    """List all accounts."""
    return db.query(AccountDB).all()


# ── TRANSACTIONS ──
@app.post("/transactions/deposit", response_model=TransactionResponse, tags=["Transactions"])
def deposit(request: DepositRequest, db: Session = Depends(get_db)):
    """Deposit money into an account."""
    account = db.query(AccountDB).filter(AccountDB.account_number == request.account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if not account.is_active:
        raise HTTPException(status_code=400, detail="Account is inactive")

    is_fraud, reason = detect_fraud(request.amount, "deposit", account.balance)

    account.balance += request.amount
    db.commit()

    txn = TransactionDB(
        id=str(uuid.uuid4()),
        account_id=account.id,
        transaction_type="deposit",
        amount=request.amount,
        balance_after=account.balance,
        description=request.description,
        is_flagged=is_fraud,
        flag_reason=reason
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@app.post("/transactions/withdraw", response_model=TransactionResponse, tags=["Transactions"])
def withdraw(request: WithdrawRequest, db: Session = Depends(get_db)):
    """Withdraw money from an account."""
    account = db.query(AccountDB).filter(AccountDB.account_number == request.account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if not account.is_active:
        raise HTTPException(status_code=400, detail="Account is inactive")
    if account.balance < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    is_fraud, reason = detect_fraud(request.amount, "withdrawal", account.balance)

    account.balance -= request.amount
    db.commit()

    txn = TransactionDB(
        id=str(uuid.uuid4()),
        account_id=account.id,
        transaction_type="withdrawal",
        amount=request.amount,
        balance_after=account.balance,
        description=request.description,
        is_flagged=is_fraud,
        flag_reason=reason
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@app.post("/transactions/transfer", tags=["Transactions"])
def transfer(request: TransferRequest, db: Session = Depends(get_db)):
    """Transfer money between two accounts."""
    from_account = db.query(AccountDB).filter(AccountDB.account_number == request.from_account).first()
    to_account = db.query(AccountDB).filter(AccountDB.account_number == request.to_account).first()

    if not from_account:
        raise HTTPException(status_code=404, detail="Source account not found")
    if not to_account:
        raise HTTPException(status_code=404, detail="Destination account not found")
    if from_account.balance < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    is_fraud, reason = detect_fraud(request.amount, "transfer", from_account.balance)

    from_account.balance -= request.amount
    to_account.balance += request.amount
    db.commit()

    debit_txn = TransactionDB(
        id=str(uuid.uuid4()),
        account_id=from_account.id,
        transaction_type="transfer_out",
        amount=request.amount,
        balance_after=from_account.balance,
        description=f"Transfer to {to_account.account_number}: {request.description}",
        is_flagged=is_fraud,
        flag_reason=reason
    )
    credit_txn = TransactionDB(
        id=str(uuid.uuid4()),
        account_id=to_account.id,
        transaction_type="transfer_in",
        amount=request.amount,
        balance_after=to_account.balance,
        description=f"Transfer from {from_account.account_number}: {request.description}",
    )
    db.add(debit_txn)
    db.add(credit_txn)
    db.commit()

    return {
        "status": "✅ Transfer successful",
        "from": from_account.account_number,
        "to": to_account.account_number,
        "amount": f"₦{request.amount:,.2f}",
        "from_balance": f"₦{from_account.balance:,.2f}",
        "is_flagged": is_fraud,
        "flag_reason": reason
    }


@app.get("/transactions/{account_number}", response_model=List[TransactionResponse], tags=["Transactions"])
def get_transactions(account_number: str, db: Session = Depends(get_db)):
    """Get transaction history for an account."""
    account = db.query(AccountDB).filter(AccountDB.account_number == account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    transactions = db.query(TransactionDB).filter(TransactionDB.account_id == account.id).order_by(TransactionDB.created_at.desc()).all()
    return transactions


@app.get("/transactions/flagged/all", response_model=List[TransactionResponse], tags=["Fraud Detection"])
def get_flagged_transactions(db: Session = Depends(get_db)):
    """Get all flagged/suspicious transactions."""
    return db.query(TransactionDB).filter(TransactionDB.is_flagged == True).all()