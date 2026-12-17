from utils.config import use_groq
from utils.logger import log, safe
from workflow.state import State

def research(state: State, search, store) -> dict:
    found, seen, errors = [], set(), []
    for task in state["plan"]["subtasks"]:
        try:
            hits = search(task) if state["mode"] != "PDF" else []
            if state["mode"] != "Web" and store:
                docs = store.search(task)
                # Take from both web and PDF when the free plan limits evidence.
                hits = hits[:1] + docs[:1] if use_groq() else hits + docs
        except Exception as exc:
            errors.append(safe(exc))
            log.warning("Search failed: %s", errors[-1])
            continue
        if use_groq():
            hits = [{**h, "content": h["content"][:600]} for h in hits[:2]]
        for hit in hits:
            key = (hit["url"] or hit["title"], "" if hit["url"] else hit["content"])
            if key not in seen:
                seen.add(key)
                found.append(hit)
    if not found:
        raise ValueError("No research results. " + (errors[0] if errors else "Try a broader query."))
    return {"sources": found[:30]}

def evidence(sources: list[dict]) -> str:
    """Numbered source block shared by later agents."""
    return "\n\n".join(f"[{i}] {s['title']} {s['url']}\n{s['content']}" for i, s in enumerate(sources, 1))
