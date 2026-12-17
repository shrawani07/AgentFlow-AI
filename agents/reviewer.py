import re
from agents.researcher import evidence
from workflow.state import Review, State

def review(state: State, llm) -> dict:
    result = llm.structured(
        "Review the report for completeness, consistency and support by the cited evidence. "
        "Approve only if adequate; otherwise give specific fixes.\n"
        f"Query: {state['query']}\nReport:\n{state['report']}\nEvidence:\n{evidence(state['sources'])}", Review)
    cited = {int(n) for group in re.findall(r"\[([\d, ]+)\]", state["report"])
             for n in re.findall(r"\d+", group)}
    if not cited or any(n < 1 or n > len(state["sources"]) for n in cited):
        result.approved = False
        result.feedback += " Citations are missing or point to nonexistent sources."
    return {"review": result.model_dump()}
