"""Streamlit dashboard."""
import json
from pathlib import Path
import streamlit as st
from services.llm_service import LLM
from services.report_service import make_pdf, references
from services.vector_store import VectorStore
from tools.pdf_reader import read_pdf
from tools.search_tool import web_search
from utils.config import missing_keys
from utils.logger import safe
from workflow.graph import build_graph

HISTORY = Path("data/history.json")
AGENTS = {"supervisor": "Plans and routes the work", "researcher": "Collects evidence",
          "analyst": "Compares and finds gaps", "writer": "Drafts the report",
          "reviewer": "Checks quality and citations"}

def history() -> list[dict]:
    try:
        return json.loads(HISTORY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []

def run(query: str, mode: str, files: list) -> None:
    if len(query.strip()) < 10 or len(query) > 4000:
        return st.error("Enter a query of 10 to 4,000 characters.")
    if missing_keys(mode):
        return st.error("Add these to .env: " + ", ".join(missing_keys(mode)))
    if mode != "Web" and not files:
        return st.error("Upload at least one PDF for this mode.")
    try:
        store = None
        if mode != "Web":
            store = VectorStore()
            store.add([p for f in files for p in read_pdf(f.name, f.getvalue())])
        state = {"query": query.strip(), "mode": mode, "trace": {}}
        with st.status("Supervisor is planning", expanded=True) as box:
            graph = build_graph(LLM(), web_search, store)
            for snapshot in graph.stream(state, stream_mode="values"):
                state = snapshot
                for name, t in state.get("trace", {}).items():
                    box.update(label=f"{name.title()}: {t['status']}")
                if state.get("trace"):
                    st.write(" → ".join(f"{n} ✓" if t["status"] == "Completed" else f"{n} ✗"
                                        for n, t in state["trace"].items()))
            box.update(state="error" if state.get("error") else "complete")
    except Exception as exc:
        return st.error(safe(exc))
    st.session_state.result = state
    HISTORY.parent.mkdir(exist_ok=True)
    HISTORY.write_text(json.dumps(history() + [{"query": query[:200], "mode": mode,
                       "completed": not state.get("error")}]), encoding="utf-8")
    if state.get("error"):
        st.error(state["error"])
    else:
        st.success("Done. Open Results to read and download the report.")

st.set_page_config(page_title="AgentFlow AI", layout="wide")
page = st.sidebar.radio("AgentFlow AI", ["Dashboard", "New research", "Agent monitoring", "Results"])
result = st.session_state.get("result", {})
st.title(page)
if page == "Dashboard":
    past = history()
    st.write("Five AI agents plan, research, analyze, write and review a cited report.")
    a, b = st.columns(2)
    a.metric("Research tasks", len(past))
    b.metric("Completed", sum(h["completed"] for h in past))
    if past:
        st.dataframe(past[::-1][:10])
    else:
        st.info("No research yet. Start in New research.")
elif page == "New research":
    query = st.text_area("Research query", height=160)
    mode = st.radio("Mode", ["Web", "PDF", "Combined"], horizontal=True)
    files = st.file_uploader("PDF documents", type="pdf", accept_multiple_files=True)
    if st.button("Run research", type="primary"):
        run(query, mode, files)
elif page == "Agent monitoring":
    for name, role in AGENTS.items():
        t = result.get("trace", {}).get(name, {"status": "Not run"})
        with st.expander(f"{name.title()} · {t['status']}"):
            st.caption(role)
            st.text("Input:\n" + t.get("input", ""))
            st.text("Output:\n" + t.get("output", ""))
            if t.get("error"):
                st.error(t["error"])
elif not result.get("report"):
    st.info("No report yet. Run a research task first.")
else:
    verdict = result.get("review", {})
    if verdict.get("approved"):
        st.success("Approved by the AI reviewer. This is not independent fact verification.")
    else:
        st.warning(f"Not approved. Check claims yourself. {verdict.get('feedback', '')} "
                   f"{'; '.join(verdict.get('unsupported_claims', []))}")
    st.markdown(result["report"])
    st.subheader("References")
    st.markdown(references(result["sources"]))
    try:
        st.download_button("Download PDF", make_pdf(result["report"], result["sources"]),
                           "agentflow_report.pdf", "application/pdf")
    except Exception as exc:
        st.error(f"PDF generation failed: {safe(exc)}")
