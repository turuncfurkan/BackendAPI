from flask import Blueprint

bp = Blueprint("health", __name__)

@bp.get("/")
def home():
    return {"status": "ok"}

@bp.get("/hello")
def hello_get():
    return {"message": "hello (GET)"}