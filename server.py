"""Web server: python server.py, then open http://127.0.0.1:8000"""
import json
import uuid

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from services.llm_service import LLM
from services.report_service import make_pdf, references
from services.vector_store import VectorStore
from tools.pdf_reader import read_pdf
from tools.search_tool import web_search
from utils.config import missing_keys
from utils.logger import safe
from workflow.graph import build_graph

app = FastAPI(title="AgentFlow AI")
reports: dict[str, dict] = {}


@app.post("/api/research")
def research(query: str = Form(...), mode: str = Form("Web"),
             files: list[UploadFile] = File(default=[])) -> StreamingResponse:
    if not 10 <= len(query.strip()) <= 4000 or mode not in ("Web", "PDF", "Combined"):
        raise HTTPException(400, "Enter a query of 10 to 4,000 characters and a valid mode.")
    if missing_keys(mode):
        raise HTTPException(400, "Add these to .env: " + ", ".join(missing_keys(mode)))
    if mode != "Web" and not files:
        raise HTTPException(400, "Upload at least one PDF for this mode.")
    try:
        pages = [] if mode == "Web" else [p for f in files for p in read_pdf(f.filename, f.file.read())]
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

    def events():
        state = {"query": query.strip(), "mode": mode, "trace": {}}
        try:
            store = None
            if pages:
                store = VectorStore()
                store.add(pages)
            graph = build_graph(LLM(), web_search, store)
            for update in graph.stream(state, stream_mode="updates"):
                for name, changes in update.items():
                    state.update(changes)
                    yield json.dumps({"agent": name, **changes["trace"][name]}) + "\n"
            if state.get("error"):
                return
            run_id = uuid.uuid4().hex
            reports[run_id] = state
            yield json.dumps({"id": run_id, "report": state["report"], "review": state["review"],
                              "references": references(state["sources"])}) + "\n"
        except Exception as exc:
            yield json.dumps({"error": safe(exc)}) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


@app.get("/api/report/{run_id}")
def download(run_id: str) -> Response:
    if run_id not in reports:
        raise HTTPException(404, "Report not found. Run the research again.")
    state = reports[run_id]
    return Response(make_pdf(state["report"], state["sources"]), media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="agentflow_report.pdf"'})


app.mount("/", StaticFiles(directory="web", html=True))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
