"""LangGraph orchestration."""
from langgraph.graph import END, START, StateGraph
from agents.analyst import analyze
from agents.researcher import research
from agents.reviewer import review
from agents.supervisor import supervise
from agents.writer import write
from utils.config import MAX_REVISIONS
from utils.logger import log, safe
from workflow.state import State

def build_graph(llm, search, store=None):
    def node(name, fn, input_key, output_key):
        def run(state: State) -> dict:
            task = str(state.get(input_key, ""))[:1500]
            try:
                out = fn(state)
            except Exception as exc:
                log.error("%s failed: %s", name, safe(exc))
                return {"error": safe(exc), "trace": {name: {"status": "Failed", "input": task,
                        "output": "", "error": safe(exc)}}}
            if name == "writer" and state.get("review"):
                out["revisions"] = state.get("revisions", 0) + 1
            return {**out, "trace": {name: {"status": "Completed", "input": task,
                    "output": str(out[output_key])[:3000], "error": ""}}}
        return run

    g = StateGraph(State)
    g.add_node("supervisor", node("supervisor", lambda s: supervise(s, llm), "query", "plan"))
    g.add_node("researcher", node("researcher", lambda s: research(s, search, store), "plan", "sources"))
    g.add_node("analyst", node("analyst", lambda s: analyze(s, llm), "sources", "analysis"))
    g.add_node("writer", node("writer", lambda s: write(s, llm), "analysis", "report"))
    g.add_node("reviewer", node("reviewer", lambda s: review(s, llm), "report", "review"))
    g.add_edge(START, "supervisor")
    for src, dst in [("supervisor", "researcher"), ("researcher", "analyst"),
                     ("analyst", "writer"), ("writer", "reviewer")]:
        g.add_conditional_edges(src, lambda s, d=dst: END if s.get("error") else d, [dst, END])

    def quality(s: State) -> str:
        done = s.get("error") or s["review"]["approved"] or s.get("revisions", 0) >= MAX_REVISIONS
        return END if done else "writer"

    g.add_conditional_edges("reviewer", quality, ["writer", END])
    return g.compile()
