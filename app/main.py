from pathlib import Path 
from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import Base, engine
from .routers import words, im, telegram

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Vocabulary Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(words.router)
app.include_router(im.router)
app.include_router(telegram.router)


@app.get("/health")
def health():
    return {"status": "ok"}


# Serves the frontend (built separately) as static files at the site root.
# If the ../frontend folder doesn't exist yet, comment this out.
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
