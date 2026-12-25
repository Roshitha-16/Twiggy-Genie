
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models import User
from backend.schemas import (
    UserRegister,
    UserLogin,
    EvalTokenRequest,
    TokenResponse
)
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(prefix="/api", tags=["Users"])


@router.post("/register", response_model=TokenResponse)
def register(data: UserRegister, db: Session = Depends(get_db)):

    email = data.email.strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    try:
        password_hash = hash_password(data.password)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    user = User(
        name=data.name,
        email=email,
        password_hash=password_hash,
        address=data.address,
        city=data.city,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    db.refresh(user)

    return {"token": create_access_token(user.id)}


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == data.email.strip().lower()
    ).first()

    if not user or not verify_password(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {"token": create_access_token(user.id)}


@router.get("/profile")
def profile(user: User = Depends(get_current_user)):

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "address": user.address,
        "city": user.city,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget
    }


@router.post("/eval/token", response_model=TokenResponse)
def evaluation_token(
    data: EvalTokenRequest,
    db: Session = Depends(get_db)
):

    user = User(
        name="Evaluation User",
        email=f"eval_{secrets.token_hex(16)}@example.com",
        password_hash=hash_password(secrets.token_hex(24)),
        address="Evaluation Address",
        city=data.city,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"token": create_access_token(user.id)}
