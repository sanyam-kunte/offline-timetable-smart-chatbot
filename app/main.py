from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from pathlib import Path

from app.chatbot import TimetableChatbot

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="Offline Timetable Chatbot")

# Mount static files
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

# Initialize chatbot
chatbot = TimetableChatbot()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    intent: str | None = None


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the frontend HTML page."""
    html_path = FRONTEND_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat API endpoint."""
    try:
        normalized_text = chatbot.normalizer.normalize(request.message)
        entities = chatbot.entities.extract(normalized_text)
        filters = chatbot._filters(entities)

        intent = chatbot._rule_intent(normalized_text, entities)
        if intent is None:
            ml_result = chatbot.classifier.predict(normalized_text)
            intent = ml_result[0] if ml_result else "GENERAL_TIMETTABLE_SEARCH"

        answer = chatbot._answer(intent, filters)

        if answer is None:
            answer = (
                "Sorry, I couldn't find matching timetable information. "
                "Please try specifying the faculty, subject, semester, "
                "section, day, or room."
            )

        return ChatResponse(response=answer, intent=intent)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"response": f"Error: {str(e)}", "intent": "ERROR"}
        )


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)