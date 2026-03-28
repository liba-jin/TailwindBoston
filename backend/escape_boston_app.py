from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes_escape_boston import router_escape_boston

load_dotenv(Path(__file__).resolve().parent.parent / '.env')

app = FastAPI(
    title="Tailwind Boston API",
    description="Standalone API for the Tailwind Boston multi-agent MVP",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "https://tailwind-boston.vercel.app",
        "https://tailwind-boston-ma6ooyc98-liba-jins-projects.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_escape_boston)


@app.get("/")
def root():
    return {"message": "Tailwind Boston API", "status": "running"}


@app.get("/health")
def health():
    return {"status": "ok"}
