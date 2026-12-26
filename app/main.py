import json
import os
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)


def get_db_path() -> str:
    return os.getenv("RESUME_DB", "resumes.db")


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Resume Builder — Alpine.js + FastAPI",
    description="Live-updating resume builder with SQLite draft storage, Jinja2 HTML rendering, and PDF print export.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResumePayload(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(default="Python Developer", max_length=120)
    location: str = ""
    email: str = ""
    phone: str = ""
    github: str = ""
    summary: str = ""
    skills: str = ""
    education: str = ""
    projects: list[dict[str, str]] = Field(default_factory=list)
    template: str = "editorial"


class DraftRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    data: ResumePayload


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/render-html", response_class=HTMLResponse)
def render_html(payload: ResumePayload):
    tpl = jinja_env.get_template("resume.html")
    skills_list = [s.strip() for s in payload.skills.split(",") if s.strip()]
    html = tpl.render(r=payload.model_dump(), skills=skills_list)
    return HTMLResponse(content=html)


@app.post("/api/drafts", status_code=201)
def save_draft(body: DraftRequest):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO drafts (title, payload_json) VALUES (?, ?)",
            (body.title.strip(), json.dumps(body.data.model_dump())),
        )
        row = conn.execute(
            "SELECT id, title, updated_at FROM drafts WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return dict(row)


@app.get("/api/drafts")
def list_drafts():
    with get_conn() as conn:
        rows = conn.execute("SELECT id, title, payload_json, updated_at FROM drafts ORDER BY id DESC").fetchall()
    return {
        "drafts": [
            {
                "id": r["id"],
                "title": r["title"],
                "data": json.loads(r["payload_json"]),
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]
    }


@app.delete("/api/drafts/{draft_id}")
def delete_draft(draft_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM drafts WHERE id = ?", (draft_id,))
    if not cur.rowcount:
        raise HTTPException(status_code=404, detail="Draft not found")
    return {"deleted": draft_id}
