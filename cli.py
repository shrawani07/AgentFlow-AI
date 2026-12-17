"""Run AgentFlow from the terminal: python cli.py "query" [--pdf a.pdf] [--pdf-only]"""
import argparse
from pathlib import Path

from services.llm_service import LLM
from services.report_service import make_pdf
from services.vector_store import VectorStore
from tools.pdf_reader import read_pdf
from tools.search_tool import web_search
from utils.config import missing_keys
from utils.logger import safe
from workflow.graph import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="AgentFlow AI")
    parser.add_argument("query")
    parser.add_argument("--pdf", action="append", default=[], help="PDF to research (repeatable)")
    parser.add_argument("--pdf-only", action="store_true", help="Skip web search")
    args = parser.parse_args()

    if not 10 <= len(args.query.strip()) <= 4000:
        raise SystemExit("Enter a query of 10 to 4,000 characters.")
    if args.pdf_only and not args.pdf:
        raise SystemExit("--pdf-only needs at least one --pdf file.")
    mode = "PDF" if args.pdf_only else "Combined" if args.pdf else "Web"
    if missing_keys(mode):
        raise SystemExit("Add these to .env: " + ", ".join(missing_keys(mode)))

    try:
        store = None
        if args.pdf:
            store = VectorStore()
            store.add([page for p in args.pdf for page in read_pdf(Path(p).name, Path(p).read_bytes())])
        state = {"query": args.query.strip(), "mode": mode, "trace": {}}
        graph = build_graph(LLM(), web_search, store)
        for update in graph.stream(state, stream_mode="updates"):
            for name, changes in update.items():
                state.update(changes)
                print(f"{name}: {changes['trace'][name]['status']}")
        if state.get("error"):
            raise SystemExit(state["error"])
        out = Path("generated_reports/report.pdf")
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(make_pdf(state["report"], state["sources"]))
    except Exception as exc:
        raise SystemExit(safe(exc))
    if not state["review"]["approved"]:
        print("Warning: the AI reviewer did not approve this report. Check its claims.")
    print(f"Report saved to {out.resolve()}")


if __name__ == "__main__":
    main()