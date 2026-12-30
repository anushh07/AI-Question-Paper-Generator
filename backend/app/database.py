import os
from .core.security import hash_password
from sqlalchemy import create_engine, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///qpg.db"))
Session = sessionmaker(engine)

class Base(DeclarativeBase): pass

class Question(Base):
    __tablename__ = "questions"
    id: Mapped[int] = mapped_column(primary_key=True)
    subject_code: Mapped[str]
    unit: Mapped[int]
    text: Mapped[str] = mapped_column(unique=True)
    question_type: Mapped[str]
    marks: Mapped[int]
    difficulty: Mapped[str]
    bloom: Mapped[str]
    topic: Mapped[str]
    def dict(self): return {c.name: getattr(self, c.name) for c in self.__table__.columns}

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="faculty")

class Paper(Base):
    __tablename__ = "papers"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    subject_code: Mapped[str]
    total_marks: Mapped[int]
    algorithm: Mapped[str]

class PaperQuestion(Base):
    __tablename__ = "paper_questions"
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id"), primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), primary_key=True)

class PaperHeader(Base):
    __tablename__ = "paper_headers"
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id"), primary_key=True)
    data: Mapped[str]

TOPICS = {1: ["arrays", "linear search", "sparse matrices"], 2: ["stacks", "queues", "linked lists"],
          3: ["binary trees", "binary search trees", "AVL trees"], 4: ["graphs", "BFS and DFS", "shortest paths"],
          5: ["hashing", "merge sort", "heaps"]}
VERBS = {"Remember": "Define the key terms of", "Understand": "Explain the working of",
         "Apply": "Solve an example problem using", "Analyze": "Analyse the complexity of",
         "Evaluate": "Justify when you would choose", "Create": "Design a solution based on"}

def init_db():
    Base.metadata.create_all(engine)
    with Session.begin() as s:
        if not s.scalar(select(User).limit(1)):
            for role, pw in (("admin", os.getenv("ADMIN_PASSWORD", "Admin@123")), ("faculty", os.getenv("FACULTY_PASSWORD", "Faculty@123"))):
                s.add(User(name=f"Demo {role}", email=f"{role}@demo.local", password_hash=hash_password(pw), role=role))
        if s.scalar(select(Question).limit(1)): return
        for u, topics in TOPICS.items():
            for b, (bloom, verb) in enumerate(VERBS.items()):
                for m, marks in enumerate([2, 5, 10]):
                    s.add(Question(subject_code="CS301", unit=u, text=f"[DEMO] {verb} {topics[m]}.",
                        question_type="Short" if marks == 2 else "Long", marks=marks,
                        difficulty=["Easy", "Medium", "Hard"][(u+b+m) % 3], bloom=bloom, topic=topics[m]))
