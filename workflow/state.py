"""Shared graph state and structured outputs."""
from typing import Annotated, TypedDict
from pydantic import BaseModel, Field

class Plan(BaseModel):
    objective: str
    subtasks: list[str] = Field(min_length=1, max_length=5, description="Search-ready questions")

class Review(BaseModel):
    approved: bool
    unsupported_claims: list[str] = []
    feedback: str = ""

def merge(a: dict, b: dict) -> dict:
    return {**a, **b}

class State(TypedDict, total=False):
    query: str
    mode: str  # Web | PDF | Combined
    plan: dict
    sources: list[dict]
    analysis: str
    report: str
    review: dict
    revisions: int
    error: str
    trace: Annotated[dict, merge]
