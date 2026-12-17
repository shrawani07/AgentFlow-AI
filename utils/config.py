"""Environment configuration."""
import os
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_REVISIONS = 2

def use_groq() -> bool:
    """Groq is used whenever its key is set; otherwise Gemini."""
    return bool(os.getenv("GROQ_API_KEY"))
MAX_PDF_MB = 10

def missing_keys(mode: str) -> list[str]:
    """Return the names of required keys that are not set."""
    keys = ["GROQ_API_KEY" if use_groq() or not os.getenv("GOOGLE_API_KEY") else "GOOGLE_API_KEY"] + (["TAVILY_API_KEY"] if mode != "PDF" else [])
    return [k for k in keys if not os.getenv(k)]
