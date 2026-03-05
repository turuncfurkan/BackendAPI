import os
import jwt
from datetime import datetime, timedelta

from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import select

from src.db import SessionLocal
from src.models import User

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return {"error": "email ve password zorunlu"}, 400

    with SessionLocal() as db:
        existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if existing:
            return {"error": "Bu email zaten kayıtlı"}, 409

        user = User(
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        return {"id": user.id, "email": user.email}, 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return {"error": "email ve password zorunlu"}, 400

    with SessionLocal() as db:
        user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if not user or not check_password_hash(user.password_hash, password):
            return {"error": "Hatalı email veya şifre"}, 401

        secret = os.getenv("SECRET_KEY", "dev-secret-key")
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "exp": datetime.utcnow() + timedelta(hours=12),
            "iat": datetime.utcnow(),
        }
        token = jwt.encode(payload, secret, algorithm="HS256")

        return {"access_token": token}