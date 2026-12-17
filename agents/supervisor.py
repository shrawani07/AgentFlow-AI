from workflow.state import Plan, State

def supervise(state: State, llm) -> dict:
    plan = llm.structured(
        "You supervise a research team. State the objective and split the query into "
        f"at most 5 focused subtasks.\nQuery: {state['query']}", Plan)
    return {"plan": plan.model_dump()}
