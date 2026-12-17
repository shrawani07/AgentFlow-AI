"""Logging with API keys redacted."""
import logging, os, re

log = logging.getLogger("agentflow")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def safe(error: object) -> str:
    """Stringify an error with secrets removed."""
    text = str(error)
    for name in ("GOOGLE_API_KEY", "GROQ_API_KEY", "TAVILY_API_KEY"):
        if os.getenv(name):
            text = text.replace(os.environ[name], "***")
    return re.sub(r"(AIza|tvly-|gsk_|AQ\.)[\w-]+", "***", text)[:500]
