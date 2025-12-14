# ==================================================
# PROJECT: FastAPI Mini Project – Task Manager API
# AUTHOR: Santhosh Kumar (santhoshk-dev)
# USE CASE: Freelancing / Backend API Development
# ==================================================

"""
PROJECT OVERVIEW
----------------
This is a complete FastAPI backend project that:
✔ Creates REST APIs
✔ Uses SQLite database
✔ Performs CRUD operations
✔ Uses Pydantic models
✔ Is production & freelancing ready

Clients hire for projects exactly like this.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3

# ---------------- APP INIT ----------------
app = FastAPI(title="Task Manager API", version="1.0")

DB_NAME = "tasks.db"

# ---------------- DATABASE ----------------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()

create_table()

# ---------------- MODELS ----------------
class TaskCreate(BaseModel):
    title: str
    description: str | None = None


class Task(TaskCreate):
    id: int
    completed: bool

# ---------------- ROUTES ----------------
@app.get("/")
def root():
    return {"message": "FastAPI Task Manager is running"}


@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description) VALUES (?, ?)",
        (task.title, task.description),
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()

    return Task(id=task_id, completed=False, **task.dict())


@app.get("/tasks", response_model=List[Task])
def get_tasks():
    conn = get_db()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()

    tasks = []
    for row in rows:
        tasks.append(
            Task(
                id=row["id"],
                title=row["title"],
                description=row["description"],
                completed=bool(row["completed"]),
            )
        )
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Task not found")

    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: TaskCreate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?
        WHERE id = ?
        """,
        (task.title, task.description, task_id),
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    row = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()

    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}

# ==================================================
# HOW TO RUN
# 1. pip install fastapi uvicorn
# 2. uvicorn main:app --reload
# 3. Open http://127.0.0.1:8000/docs
# ==================================================
