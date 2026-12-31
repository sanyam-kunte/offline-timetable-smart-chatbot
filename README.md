# Offline Timetable Chatbot

A 100% offline, local AI-powered academic timetable query system built with Python, FastAPI, scikit-learn, RapidFuzz, and SQLite. It answers natural-language questions about class schedules, faculty assignments, subjects, rooms, and labs without requiring an internet connection or external APIs.

## Features

- **100% Offline Execution**: Runs completely locally using SQLite and a lightweight scikit-learn NLP model.
- **Hybrid Intent Detection**: Combines deterministic rule-based intent matching (`app/chatbot.py`) with a TF-IDF (word + character n-grams) + Logistic Regression intent classifier (`app/intent_classifier.py`) across 12 intents.
- **Text Normalization & Typo Correction**: Normalizes casing, punctuation, ordinals, and common spelling mistakes (`app/normalizer.py`).
- **Exact & Fuzzy Entity Extraction**: Extracts faculty names, subjects, semesters, sections, days, rooms, labs, and times using alias matching and RapidFuzz fuzzy matching (`app/entity_extractor.py`).
- **Web Chat UI & REST API**: Includes a FastAPI backend (`app/main.py`) and a self-contained browser chat interface (`frontend/index.html`).

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **NLP & Matching**: scikit-learn, RapidFuzz, pandas, NumPy
- **Database**: SQLite
- **Frontend**: HTML, CSS, Vanilla JavaScript

## Project Structure

```text
offline-timetable-smart-chatbot/
├── app/
│   ├── chatbot.py            # Core chatbot orchestration & rule-based intent routing
│   ├── config.py             # Paths and matching thresholds
│   ├── database.py           # SQLite connection and query helpers
│   ├── entity_extractor.py   # Exact + fuzzy entity extraction
│   ├── intent_classifier.py  # TF-IDF + Logistic Regression classifier
│   ├── main.py               # FastAPI server and API endpoints
│   ├── normalizer.py         # Text normalization and typo correction
│   └── query_engine.py       # Parameterized SQL queries per intent
├── data/
│   ├── aliases.json          # Canonical names, aliases, and synonyms
│   ├── intents.csv           # 300 labeled queries across 12 intents
│   ├── intent_review.csv     # Dataset curation log
│   └── timetable.csv         # Timetable records (108 rows)
├── frontend/
│   └── index.html            # Single-file chat web interface
├── intent/
│   └── trainer.py            # Standalone intent model experiment script
├── scripts/
│   ├── init_database.py      # Builds data/timetable.db from data/timetable.csv
│   ├── train_intent_model.py # Trains and saves models/intent_model.pkl
│   ├── evaluate.py           # Intent classifier train/test split evaluation
│   ├── evaluate_end_to_end.py# Rule + ML intent evaluation on data/intents.csv
│   └── setup_database.py     # Minimal sample database helper
├── tests/                    # Normalizer, classifier, and database test scripts
├── requirements.txt
└── README.md
```

## Setup & Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/sanyam-kunte/offline-timetable-smart-chatbot.git
   cd offline-timetable-smart-chatbot
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv
   ```

   - **Windows**:
     ```bash
     .venv\Scripts\activate
     ```
   - **macOS / Linux**:
     ```bash
     source .venv/bin/activate
     ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the SQLite database and train the intent model**

   ```bash
   python scripts/init_database.py
   python scripts/train_intent_model.py
   ```

   This generates `data/timetable.db` (108 timetable rows) and `models/intent_model.pkl` (trained on 300 examples across 12 intents).

## Running the Application

Start the FastAPI server:

```bash
python -m app.main
```

Open your browser at `http://localhost:8000`.

## API Endpoints

### `GET /api/health`

Health check endpoint:

```json
{"status": "ok"}
```

### `POST /api/chat`

Send a natural-language timetable question:

**Request**
```json
{
  "message": "Who teaches Java Programming?"
}
```

**Response**
```json
{
  "response": "Faculty: Abhishek Mahajan",
  "intent": "FACULTY_BY_SUBJECT"
}
```

## Supported Query Types

| Intent | Example Query |
| :--- | :--- |
| `FACULTY_BY_SUBJECT` | "Who teaches Java Programming?" |
| `SUBJECTS_BY_FACULTY` | "What does Abhishek Mahajan teach?" |
| `FACULTY_BY_CLASS` | "Which faculty members teach BCA 3rd Semester?" |
| `ROOM_BY_CLASS` | "Which room for BCA 2nd Semester?" |
| `CLASS_BY_ROOM` | "Show the class in Room 204." |
| `LAB_OCCUPANCY` | "Who uses Lab 1?" |
| `ROOM_OCCUPANCY` | "Who is using Room 203?" |
| `SUBJECT_BY_CLASS` | "Which subjects are taught to BCA 1st Semester?" |
| `FACULTY_SCHEDULE` | "What is Priya Sharma's schedule?" |
| `CLASS_SCHEDULE` | "Timetable for BCA 3rd Semester Section A" |
| `ROOM_SCHEDULE` | "What is scheduled in Room 202?" |
| `GENERAL_TIMETABLE_SEARCH` | "What is happening on Tuesday at 12:00 in Room 204?" |

## Evaluation & Tests

Run the intent classifier split evaluation:

```bash
python scripts/evaluate.py
```

Run the hybrid rule + ML evaluation across all 300 questions in `data/intents.csv` (achieves **84.00%** intent accuracy — 252/300):

```bash
python -m scripts.evaluate_end_to_end
```

Run component checks:

```bash
python -m tests.test_normalizer
python -m tests.test_intent_classifier
```
