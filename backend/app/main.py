import json
from typing import Literal
from fastapi import FastAPI, HTTPException, Response, Depends, Request
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from .database import *
from .algorithms import run, ALGORITHMS, Infeasible
from .pdf_generator import build_pdf

from .core.security import guard, hash_password, verify_password, make_token
init_db()
app = FastAPI(title="AI Question Paper Generator", dependencies=[Depends(guard)])

class NewQuestion(BaseModel):
    subject_code: str
    unit: int = Field(ge=1)
    text: str = Field(min_length=5)
    question_type: str
    marks: int = Field(gt=0)
    difficulty: Literal["Easy", "Medium", "Hard"]
    bloom: Literal["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
    topic: str

class Config(BaseModel):
    subject_code: str = "CS301"
    total_marks: int = Field(70, gt=0, le=200)
    num_questions: int = Field(14, gt=0, le=50)
    difficulty: dict[str, float] = {"Easy": 30, "Medium": 50, "Hard": 20}
    unit: dict[str, float] = {str(i): 20 for i in range(1, 6)}
    bloom: dict[str, float] = {"Remember": 10, "Understand": 20, "Apply": 30, "Analyze": 20, "Evaluate": 10, "Create": 10}
    algorithm: Literal["randomization", "greedy", "backtracking", "hybrid"] = "hybrid"
    strict: bool = False
    tolerance: float = Field(10, ge=0)
    seed: int | None = None
    sections: dict[int, int] | None = None

    @model_validator(mode="after")
    def sums(self):
        for d in ("difficulty", "unit", "bloom"):
            if abs(sum(getattr(self, d).values())-100) > 0.01: raise ValueError(f"{d} percentages must total 100")
        if self.sections:
            if min(self.sections.values()) < 0 or sum(self.sections.values()) != self.num_questions or sum(k*n for k, n in self.sections.items()) != self.total_marks:
                raise ValueError("Section counts must match the number of questions and total marks")
            self.sections = {k: n for k, n in self.sections.items() if n}
        return self

def load(s, cfg):
    rows = s.scalars(select(Question).where(Question.subject_code == cfg.subject_code).order_by(Question.id))
    pool = [q.dict() for q in rows if str(q.unit) in cfg.unit and cfg.unit[str(q.unit)] > 0]
    last = select(Paper.id).where(Paper.subject_code == cfg.subject_code).order_by(Paper.id.desc()).limit(2)
    recent = set(s.scalars(select(PaperQuestion.question_id).where(PaperQuestion.paper_id.in_(last))))
    return pool, {**cfg.model_dump(), "recent": recent}

@app.get("/api/questions")
def questions(page: int = 1, size: int = 20):
    with Session() as s:
        return [q.dict() for q in s.scalars(select(Question).order_by(Question.id).offset((max(page,1)-1)*size).limit(size))]

@app.post("/api/questions", status_code=201)
def add_question(q: NewQuestion):
    with Session.begin() as s:
        if s.scalar(select(Question).where(Question.text == q.text)): raise HTTPException(409, "Duplicate question")
        row = Question(**q.model_dump()); s.add(row); s.flush()
        return row.dict()

@app.post("/api/papers/generate")
def generate(cfg: Config, request: Request):
    with Session.begin() as s:
        try: result = run(cfg.algorithm, *load(s, cfg))
        except Infeasible as e: raise HTTPException(422, str(e))
        if not result["valid"]: raise HTTPException(422, result["violations"])
        paper = Paper(user_id=request.state.user["id"], subject_code=cfg.subject_code, total_marks=cfg.total_marks, algorithm=cfg.algorithm)
        s.add(paper); s.flush()
        s.add_all(PaperQuestion(paper_id=paper.id, question_id=q["id"]) for q in result["paper"])
        s.add(PaperHeader(paper_id=paper.id, data=new_header(s, paper).model_dump_json()))
        return {"id": paper.id, **result}

@app.post("/api/compare")
def compare(cfg: Config):
    out = []
    with Session() as s:
        pool, c = load(s, cfg)
    for name in ALGORITHMS:
        try:
            r = run(name, pool, c); r.pop("paper"); out.append(r)
        except Infeasible as e: out.append({"algorithm": name, "valid": False, "violations": [str(e)]})
    return out

@app.get("/api/papers/{pid}/pdf")
def pdf(pid: int, request: Request):
    with Session() as s:
        paper = s.get(Paper, pid)
        u = request.state.user
        if not paper or (u["role"] != "admin" and paper.user_id != u["id"]): raise HTTPException(404, "Paper not found")
        qs = s.scalars(select(Question).join(PaperQuestion).where(PaperQuestion.paper_id == pid).order_by(Question.marks, Question.unit, Question.id)).all()
        return Response(build_pdf(paper, qs, get_header(s, paper)), media_type="application/pdf")

def unused(s, qid):
    row = s.get(Question, qid)
    if not row: raise HTTPException(404, "Question not found")
    if s.scalar(select(PaperQuestion).where(PaperQuestion.question_id == qid).limit(1)):
        raise HTTPException(409, "This question is in a saved paper, so it can't be changed or deleted.")
    return row

@app.put("/api/questions/{qid}")
def edit_question(qid: int, q: NewQuestion):
    with Session.begin() as s:
        row = unused(s, qid)
        if s.scalar(select(Question).where(Question.text == q.text, Question.id != qid)): raise HTTPException(409, "Duplicate question")
        for k, v in q.model_dump().items(): setattr(row, k, v)
        return row.dict()

@app.delete("/api/questions/{qid}", status_code=204)
def delete_question(qid: int):
    with Session.begin() as s: s.delete(unused(s, qid))

@app.get("/api/papers")
def papers(request: Request):
    u = request.state.user
    with Session() as s:
        return [{"id": p.id, "subject": p.subject_code, "marks": p.total_marks, "algorithm": p.algorithm}
                for p in s.scalars(select(Paper).order_by(Paper.id.desc())) if u["role"] == "admin" or p.user_id == u["id"]]

class Login(BaseModel):
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    password: str = Field(min_length=8)

class Register(Login):
    name: str = Field(min_length=2)

def session(u): return {"token": make_token(u)}

@app.post("/api/auth/register", status_code=201)
def register(body: Register):
    with Session.begin() as s:
        if s.scalar(select(User).where(User.email == body.email.lower())): raise HTTPException(409, "Email already registered")
        u = User(name=body.name, email=body.email.lower(), password_hash=hash_password(body.password))
        s.add(u); s.flush()
        return session(u)

@app.post("/api/auth/login")
def login(body: Login):
    with Session() as s:
        u = s.scalar(select(User).where(User.email == body.email.lower()))
        if not u or not verify_password(body.password, u.password_hash): raise HTTPException(401, "Wrong email or password")
        return session(u)

@app.get("/api/auth/me")
def me(request: Request): return request.state.user

class Header(BaseModel):
    college: str = "Rungta College of Engineering and Technology, Bhilai"
    exam: str = "Mid-Semester Examination"
    course: str = "B.Tech"
    specialization: str = ""
    year: str = ""
    semester: str = ""
    subject_name: str = ""
    subject_code: str = ""
    date: str = ""
    day: str = ""
    duration: str = "3 hours"
    instructions: str = "Answer all questions."

def blank_header(paper):
    return Header(subject_code=paper.subject_code, subject_name="Data Structures" if paper.subject_code == "CS301" else "")

def get_header(s, paper):
    row = s.get(PaperHeader, paper.id)
    return Header(**json.loads(row.data)) if row else blank_header(paper)

def new_header(s, paper):
    """Copy the owner's latest details, leaving date and day blank."""
    prev = s.execute(select(PaperHeader, Paper).join(Paper).where(Paper.user_id == paper.user_id).order_by(Paper.id.desc()).limit(1)).first()
    if not prev: return blank_header(paper)
    h = Header(**json.loads(prev[0].data))
    h.date = h.day = ""
    if prev[1].subject_code != paper.subject_code:
        h.subject_code, h.subject_name = paper.subject_code, blank_header(paper).subject_name
    return h

def owned(s, pid, request):
    paper, u = s.get(Paper, pid), request.state.user
    if not paper or (u["role"] != "admin" and paper.user_id != u["id"]): raise HTTPException(404, "Paper not found")
    return paper

@app.get("/api/papers/{pid}")
def one_paper(pid: int, request: Request):
    with Session() as s:
        paper = owned(s, pid, request)
        qs = s.scalars(select(Question).join(PaperQuestion).where(PaperQuestion.paper_id == pid)).all()
        return {"id": pid, "marks": paper.total_marks, "header": get_header(s, paper), "questions": [q.dict() for q in qs]}

@app.put("/api/papers/{pid}/header")
def save_header(pid: int, header: Header, request: Request):
    with Session.begin() as s:
        owned(s, pid, request)
        s.merge(PaperHeader(paper_id=pid, data=header.model_dump_json()))
    return header

from pathlib import Path
from fastapi.staticfiles import StaticFiles
dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if dist.exists(): app.mount("/", StaticFiles(directory=dist, html=True))
