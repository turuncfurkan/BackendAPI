from datetime import datetime
from flask import Blueprint, request
from sqlalchemy import select

from src.db import SessionLocal
from src.models import Task

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _task_to_dict(t: Task):
    return {
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "due_date": (t.due_date.isoformat() if t.due_date else None),
        "is_done": t.is_done,
        "created_at": (t.created_at.isoformat() if t.created_at else None),
    }
    


@bp.get("")
def list_tasks():
    done = request.args.get("done")  # "true" | "false" | None

    stmt = select(Task).order_by(Task.id.desc())
    if done == "false":
        stmt = stmt.where(Task.is_done == False)  # noqa: E712
    elif done == "true":
        stmt = stmt.where(Task.is_done == True)  # noqa: E712

    with SessionLocal() as db:
        tasks = db.execute(stmt).scalars().all()
        return [_task_to_dict(t) for t in tasks]


@bp.post("")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return {"error": "title zorunlu"}, 400

    description = data.get("description")

    # ISO format bekliyoruz: "2026-03-10T18:00:00"
    due_date_raw = data.get("due_date")
    due_date = None
    if due_date_raw:
        try:
            due_date = datetime.fromisoformat(str(due_date_raw))
        except ValueError:
            return {"error": "due_date ISO format olmalı. Örn: 2026-03-10T18:00:00"}, 400

    with SessionLocal() as db:
        task = Task(title=title, description=description, due_date=due_date, is_done=False)
        db.add(task)
        db.commit()
        db.refresh(task)
        return _task_to_dict(task), 201


@bp.delete("/<int:task_id>")
def delete_task(task_id: int):
    with SessionLocal() as db:
        task = db.get(Task, task_id)
        if not task:
            return {"error": "Task bulunamadı"}, 404
        db.delete(task)
        db.commit()
        return {"status": "deleted"}


@bp.patch("/<int:task_id>/done")
def mark_done(task_id: int):
    with SessionLocal() as db:
        task = db.get(Task, task_id)
        if not task:
            return {"error": "Task bulunamadı"}, 404
        task.is_done = True
        db.commit()
        db.refresh(task)
        return _task_to_dict(task)


@bp.patch("/<int:task_id>")
def update_task(task_id: int):
    data = request.get_json(silent=True) or {}

    with SessionLocal() as db:
        task = db.get(Task, task_id)
        if not task:
            return {"error": "Task bulunamadı"}, 404

        if "title" in data:
            title = (data.get("title") or "").strip()
            if not title:
                return {"error": "title boş olamaz"}, 400
            task.title = title

        if "description" in data:
            task.description = data.get("description")

        if "due_date" in data:
            due_date_raw = data.get("due_date")
            if due_date_raw in (None, ""):
                task.due_date = None
            else:
                try:
                    task.due_date = datetime.fromisoformat(str(due_date_raw))
                except ValueError:
                    return {"error": "due_date ISO format olmalı. Örn: 2026-03-10T18:00:00"}, 400

        if "is_done" in data:
            task.is_done = bool(data.get("is_done"))

        db.commit()
        db.refresh(task)
        return _task_to_dict(task)