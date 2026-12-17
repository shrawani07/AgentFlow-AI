"""Gemini wrapper with timeout and retries."""
from typing import TypeVar
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel
from utils.config import GROQ_MODEL, MODEL, use_groq

T = TypeVar("T", bound=BaseModel)

class LLM:
    def __init__(self) -> None:
        if use_groq():
            from langchain_groq import ChatGroq
            # Small limits keep requests inside the free plan's tokens-per-minute cap.
            self.model = ChatGroq(model=GROQ_MODEL, timeout=90, max_retries=6,
                                  max_tokens=2000, reasoning_effort="low")
        else:
            self.model = ChatGoogleGenerativeAI(model=MODEL, timeout=90, max_retries=3)

    def text(self, prompt: str) -> str:
        out = str(self.model.invoke(prompt).text).strip()
        if not out:
            raise ValueError("The model returned an empty response.")
        return out

    def structured(self, prompt: str, schema: type[T]) -> T:
        out = self.model.with_structured_output(schema, method="json_schema").invoke(prompt)
        if out is None:
            raise ValueError("The model returned incomplete structured output.")
        return out
