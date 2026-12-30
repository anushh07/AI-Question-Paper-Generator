# 🎓 AI Question Paper Generator

### Automated Examination Paper Generation Using AI Algorithms

An intelligent web-based application designed to simplify and automate the process of examination question paper generation. The system generates balanced question papers from a structured question bank using four different algorithms: Randomization, Greedy, Backtracking, and Hybrid.

The generated papers consider marks distribution, difficulty levels, syllabus units, topics, and Bloom's Taxonomy to maintain balanced examination patterns.

## Live Demo

[Click here to view the live project](https://ai-question-paper-generator-1zhl.onrender.com)

## ✨ Features

- 🔐 Secure faculty login and authentication.
- 📚 Question bank management (Add, Edit, Delete and Search).
- 🎯 Automatic question paper generation.
- 🧠 Four intelligent question selection algorithms.
- ⚖️ Balanced distribution of marks and difficulty levels.
- 📖 Syllabus unit and Bloom's Taxonomy coverage.
- 🚫 Duplicate question prevention.
- 📄 Question paper preview and editing.
- 📥 Download generated papers in PDF format.
- 📊 Compare the performance of different algorithms.
- 📈 Dashboard with question statistics and visualizations.

## 🧠 Algorithms Implemented

1. **Randomization Algorithm:** Selects questions randomly while maintaining the required section pattern.
2. **Greedy Algorithm:** Selects the highest-scoring question at each step based on predefined criteria.
3. **Backtracking Algorithm:** Explores different question combinations and reverses unsuitable choices to find a balanced paper.
4. **Hybrid Algorithm:** Combines greedy scoring with backtracking to improve question selection.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| PDF Generation | ReportLab |
| Authentication | JWT |
| Charts | Recharts |
| API Communication | Axios |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/anushh07/AI-Question-Paper-Generator.git
cd AI-Question-Paper-Generator
```

### 2. Setup the backend

```bash
cd backend
pip install -r requirements.txt
```

### 3. Start the backend server

```bash
uvicorn app.main:app
```

Open the application at:

`http://127.0.0.1:8000`

### 4. Run backend tests

```bash
pytest -q
```

### 5. Run the frontend separately (development)

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## 📊 Algorithm Comparison

The algorithms were tested using the same demonstration question bank and examination pattern.

| Algorithm | Match Percentage |
|---|---:|
| Randomization | 61.90% |
| Greedy | 86.67% |
| Backtracking | 79.52% |
| Hybrid | 91.90% |

*Results are from one demonstration run and may vary between executions.*

## 🎯 Project Objective

The main objective is to reduce the time and manual effort required by faculty members to prepare examination question papers while maintaining proper syllabus coverage, balanced difficulty levels, and structured marks distribution.

## 🚀 Future Enhancements

- Excel and CSV question bank import.
- DOCX question paper export.
- Advanced analytics and reporting.
- Automatic difficulty and Bloom's Taxonomy classification.
- Subject and unit management.

## 🖥️ Application Screenshots

### 1. Dashboard
![Dashboard](project-screenshots/screenshots/dashboard.webp)

### 2. Question Bank
![Question Bank](project-screenshots/screenshots/question-bank.webp)

### 3. Generate Question Paper
![Generate Paper](project-screenshots/screenshots/generate-paper.webp)

### 4. Algorithm Comparison
![Compare Algorithms](project-screenshots/screenshots/compare-algorithms.webp)

## 👩‍💻 Project Contributors

- Anjali Yadav
- Komal Kumari
- Anushka Tiwari

**Project Guide:** Prof. Deepak Pandey

**Department:** Artificial Intelligence

**College:** Rungta College of Engineering and Technology, Bhilai

---

⭐ If you find this project interesting, consider giving the repository a star!
