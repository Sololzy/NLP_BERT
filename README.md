# 🎓 Smart Academic Assistant System

Hệ thống Trợ giảng và Quản lý Học vụ Thông minh — BERT-powered

## Features

### Module 1: Question Answering (Hỏi đáp thông minh)
- BERT fine-tuned on SQuAD 2.0 (`deepset/bert-base-cased-squad2`)
- Extractive QA from context documents
- Confidence scoring
- Question history & analytics

### Module 2: Plagiarism Checker (Kiểm tra đạo văn)
- Sentence-BERT (`all-MiniLM-L6-v2`) for semantic similarity
- Sentence-level comparison with cosine similarity
- Flagged pairs with similarity percentages
- Adjustable threshold

### System Features
- Role-based access (Student / Teacher)
- JWT authentication
- Teacher dashboard with analytics
- Modern dark-theme UI with glassmorphism

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Frontend | HTML + CSS + JavaScript |
| QA Model | `deepset/bert-base-cased-squad2` |
| Plagiarism Model | `all-MiniLM-L6-v2` (Sentence-BERT) |
| Database | SQLite + SQLAlchemy |
| Auth | JWT (python-jose) |

## Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Run the Server
```bash
cd backend
python run.py
```

The server starts at `http://localhost:8000`

### 3. Access the Application
- **Login page**: http://localhost:8000/
- **API docs**: http://localhost:8000/docs
- Register as Student or Teacher to explore

### 4. First-time Notes
- First request to QA or Plagiarism will download BERT models (~500MB)
- Requires Python 3.9+ and ~4GB RAM
- GPU recommended but not required

## Project Structure

```
NLP/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── models/              # Database models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # NLP services (BERT QA + SBERT)
│   │   └── utils/               # Auth utilities
│   ├── data/
│   │   ├── contexts/            # QA context documents
│   │   └── uploads/             # Uploaded files
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html               # Login page
│   ├── student.html             # Student portal
│   ├── teacher.html             # Teacher dashboard
│   ├── css/style.css            # Design system
│   └── js/                      # Client-side logic
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Current user info |
| POST | `/api/qa/ask` | Ask a question (BERT QA) |
| GET | `/api/qa/contexts` | List available contexts |
| POST | `/api/plagiarism/check` | Check plagiarism between texts |
| POST | `/api/plagiarism/submissions` | Submit assignment |
| GET | `/api/dashboard/stats` | Dashboard statistics |
| GET | `/api/dashboard/top-questions` | Most asked questions |
