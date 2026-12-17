# AgentFlow AI
Multi-agent research and report generation with LangGraph, Gemini, Tavily, ChromaDB and Streamlit.

**Problem:** manual research, comparison and report writing is slow. Five agents automate it.

**Features:** web, PDF and combined research; reviewer loop (max 2 revisions); agent trace; cited PDF export.

```mermaid
flowchart TD
  Q[Query] --> S[Supervisor] --> R[Researcher] --> A[Analyst] --> W[Writer] --> V[Reviewer]
  V -->|rejected, under 2 revisions| W
  V -->|approved or limit reached| F[Final report]
```
Any agent failure ends the graph with a visible error.

**Layout:** `agents/`, `workflow/` (state, graph), `tools/` (search, PDF), `services/` (Gemini, Chroma, report), `utils/`, `app.py`.

## Setup (Windows PowerShell, Python 3.11 or 3.12)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
.venv\Scripts\python -m pytest
.venv\Scripts\python -m streamlit run app.py
```
Keys: Gemini at https://aistudio.google.com/apikey, Tavily at https://app.tavily.com.

## Example queries
- Compare LangChain, LlamaIndex and CrewAI for enterprise AI applications.
- Summarize the risks described in the uploaded PDF.

## Deployment (Streamlit Community Cloud)
Push to GitHub, create an app at https://share.streamlit.io with `app.py`, and add both keys under Secrets as top-level `NAME="value"` lines. A public app spends your API quota, so restrict access. History is shared and temporary.

## Screenshots
_Add Dashboard, Monitoring and Results screenshots here._

## Limitations
AI review is not fact verification. No OCR. The PDF uses a Latin font, so other scripts may not render. The vector index lasts one run.

## Future work
Persistent index, parallel research, Unicode fonts.
