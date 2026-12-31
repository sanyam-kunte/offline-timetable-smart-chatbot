from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
DATA_DIR=BASE_DIR/"data"
MODEL_DIR=BASE_DIR/"models"
LOG_DIR=BASE_DIR/"logs"
DATABASE_PATH=DATA_DIR/"timetable.db"
CONFIDENCE_THRESHOLD=0.60
MAX_RESULTS=10
ENTITY_FUZZY_THRESHOLD=80