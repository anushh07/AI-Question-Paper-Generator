import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
import pytest
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
login = client.post("/api/auth/login", json={"email": "faculty@demo.local", "password": "Faculty@123"})
client.headers["Authorization"] = "Bearer " + login.json()["token"]

@pytest.mark.parametrize("name", ["randomization", "greedy", "backtracking", "hybrid"])
def test_generate_and_pdf(name):
    r = client.post("/api/papers/generate", json={"algorithm": name, "seed": 1})
    assert r.status_code == 200, r.text
    p = r.json()["paper"]
    assert len(p) == 14 and sum(q["marks"] for q in p) == 70 and len({q["id"] for q in p}) == 14
    assert client.get(f"/api/papers/{r.json()['id']}/pdf").content.startswith(b"%PDF")

def test_seed_is_reproducible():
    from app.main import Config, load, Session
    from app.algorithms import run
    with Session() as s: pool, c = load(s, Config(seed=7))
    ids = lambda: [q["id"] for q in run("randomization", pool, c)["paper"]]
    assert ids() == ids()

def test_insufficient_and_invalid():
    assert client.post("/api/papers/generate", json={"total_marks": 200, "num_questions": 2}).status_code == 422
    assert client.post("/api/papers/generate", json={"difficulty": {"Easy": 50}}).status_code == 422

def test_edit_delete():
    q = {"subject_code": "X1", "unit": 1, "text": "Temporary question", "question_type": "Short", "marks": 2,
         "difficulty": "Easy", "bloom": "Apply", "topic": "t"}
    i = client.post("/api/questions", json=q).json()["id"]
    assert client.put(f"/api/questions/{i}", json={**q, "marks": 5}).json()["marks"] == 5
    assert client.delete(f"/api/questions/{i}").status_code == 204
    used = client.post("/api/papers/generate", json={}).json()["paper"][0]["id"]
    assert client.delete(f"/api/questions/{used}").status_code == 409

@pytest.mark.parametrize("name", ["randomization", "greedy", "backtracking", "hybrid"])
def test_sections(name):
    r = client.post("/api/papers/generate", json={"algorithm": name, "sections": {"2": 5, "5": 6, "10": 3}})
    assert sorted(q["marks"] for q in r.json()["paper"]) == [2]*5 + [5]*6 + [10]*3

def test_auth_and_ownership():
    pid = client.post("/api/papers/generate", json={}).json()["id"]
    other = TestClient(app)
    assert other.get("/api/questions").status_code == 401
    assert other.post("/api/auth/login", json={"email": "faculty@demo.local", "password": "wrong-pass"}).status_code == 401
    t = other.post("/api/auth/register", json={"name": "New", "email": "n@x.in", "password": "password1"}).json()["token"]
    assert other.get(f"/api/papers/{pid}/pdf", headers={"Authorization": "Bearer " + t}).status_code == 404
