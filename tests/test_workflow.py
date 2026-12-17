import io
import pytest
from reportlab.pdfgen import canvas
from services.report_service import make_pdf
from tools.pdf_reader import read_pdf
from tools.search_tool import web_search
from workflow.graph import build_graph
from workflow.state import Plan, Review, merge

SRC = [{"title": "Doc", "url": "https://example.com", "content": "fact"}]

class FakeLLM:
    def __init__(self, *approvals):
        self.approvals = list(approvals)
    def text(self, prompt):
        return "# T\n## Executive Summary\nA fact [1]"
    def structured(self, prompt, schema):
        if schema is Plan:
            return Plan(objective="o", subtasks=["q"])
        return Review(approved=self.approvals.pop(0))

def run(llm, search=lambda q: SRC):
    return build_graph(llm, search).invoke({"query": "question", "mode": "Web"})

@pytest.mark.parametrize("approvals,revisions", [([True], 0), ([False, True], 1), ([False] * 3, 2)])
def test_review_loop(approvals, revisions):
    out = run(FakeLLM(*approvals))
    assert out.get("revisions", 0) == revisions and len(out["trace"]) == 5

def test_empty_search_stops_graph():
    out = run(FakeLLM(), lambda q: [])
    assert out["error"] and "analyst" not in out["trace"]

def test_search_filters_irrelevant():
    class Client:
        def search(self, *a, **k):
            return {"results": [{"url": "u", "content": "c", "score": 0.9},
                                {"url": "v", "content": "c", "score": 0.1}]}
    assert [r["url"] for r in web_search("q", Client())] == ["u"]

def test_pdf_extraction_and_validation():
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(50, 700, "hello")
    c.save()
    assert "hello" in read_pdf("a.pdf", buf.getvalue())[0][1]
    with pytest.raises(ValueError):
        read_pdf("b.pdf", b"nope")

def test_state_merge_and_report():
    assert merge({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}
    assert make_pdf("# T\n|a|b|\n|-|-|\n|<x>|**y**|", SRC).startswith(b"%PDF")
