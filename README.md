# Resume Builder — Alpine.js + FastAPI

Fill out a form and watch your resume update live — built with **Alpine.js**, **Vanilla JS**, **FastAPI**, **Jinja2**, and **SQLite**.

- **Live Preview:** Instant updates as you type with `Editorial` & `Clean` layouts
- **Print / Save PDF:** Clean `@media print` styling exports only the formatted resume
- **Draft Storage:** Save and manage drafts via FastAPI + SQLite (`/api/drafts`)
- **Server-Side Render:** Jinja2 HTML rendering endpoint (`/api/render-html`)
- **Interactive Portfolio Demo:** https://surendrakummukuri.github.io/#demo/resume-builder

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` in your browser.

## Run Tests

```bash
pytest
```
