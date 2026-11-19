import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
# Groq renames/retires models now and then. If you get a "model not found" error,
# pick a current one from https://console.groq.com/docs/models and set LLM_MODEL in .env
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
