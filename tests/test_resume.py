from fastapi.testclient import TestClient


def test_resume_drafts_and_render(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUME_DB", str(tmp_path / "test_resumes.db"))
    from app.main import app

    payload = {
        "name": "Surendra Kummukuri",
        "role": "Python Backend Developer",
        "location": "Hyderabad",
        "email": "surendrakummukuri@gmail.com",
        "phone": "9014565808",
        "github": "github.com/surendrakummukuri",
        "summary": "Building FastAPI backends.",
        "skills": "Python, FastAPI, SQL",
        "education": "B.Tech AI & ML",
        "projects": [{"title": "ShopKart", "stack": "FastAPI, SQL", "desc": "E-commerce REST API."}],
        "template": "editorial",
    }

    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}

        rendered = client.post("/api/render-html", json=payload)
        assert rendered.status_code == 200
        assert "Surendra Kummukuri" in rendered.text
        assert "ShopKart" in rendered.text

        saved = client.post("/api/drafts", json={"title": "Main Resume", "data": payload})
        assert saved.status_code == 201
        draft_id = saved.json()["id"]

        listed = client.get("/api/drafts").json()
        assert len(listed["drafts"]) == 1

        deleted = client.delete(f"/api/drafts/{draft_id}")
        assert deleted.status_code == 200
