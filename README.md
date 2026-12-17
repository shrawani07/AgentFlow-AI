# AgentFlow AI – Multi-Agent Research & Report Generation System

An AI-powered multi-agent research and report generation platform built using Python, FastAPI, LangChain, LangGraph, Groq, Gemini, Tavily, and ChromaDB.

## Problem Statement

Manual research, information gathering, comparison, and report writing are time-consuming processes.

AgentFlow AI automates this workflow using five specialized AI agents that collaborate to research topics, analyze information, generate reports, and review the final output.

## Features

- **Multi-Agent Architecture:** Five specialized agents – Supervisor, Researcher, Analyst, Writer, and Reviewer.
- **Web Research:** Collects relevant information using Tavily Search API.
- **PDF Research:** Upload and analyze PDF documents.
- **Combined Research:** Perform web and PDF-based research together.
- **AI-Powered Analysis:** Analyzes collected information and generates meaningful insights.
- **Reviewer Feedback Loop:** Reviews reports and allows a maximum of two revisions.
- **Agent Execution Monitoring:** Displays real-time agent execution updates.
- **PDF Export:** Generates downloadable research reports with source references.
- **Streaming Responses:** Uses NDJSON streaming to communicate agent progress to the frontend.
- **Error Handling:** Handles agent failures and displays errors.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| HTML, CSS, JavaScript | Frontend development |
| FastAPI | Backend API |
| LangChain | LLM integration |
| LangGraph | Multi-agent orchestration |
| Groq API | Primary LLM provider |
| Google Gemini | Alternative LLM provider |
| Tavily | Web search |
| ChromaDB | Vector database |
| Uvicorn | ASGI server |
| ReportLab | PDF report generation |

## Multi-Agent Architecture

AgentFlow AI consists of five specialized agents:

1. **Supervisor Agent:** Understands the research query and coordinates the workflow.
2. **Research Agent:** Collects relevant information from web sources and uploaded PDFs.
3. **Analysis Agent:** Analyzes collected information and identifies important insights.
4. **Writer Agent:** Generates a structured research report.
5. **Reviewer Agent:** Evaluates the report and provides feedback for improvement.

LangGraph manages agent execution, shared workflow state, conditional routing, and reviewer feedback.

### Workflow

```text
             USER QUERY
                  |
                  v
           SUPERVISOR AGENT
                  |
                  v
            RESEARCH AGENT
                  |
                  v
            ANALYSIS AGENT
                  |
                  v
             WRITER AGENT
                  |
                  v
            REVIEWER AGENT
                  |
             QUALITY CHECK
                  |
          +-------+-------+
          |               |
       Approved        Rejected
          |               |
          v               v
     FINAL REPORT    WRITER REVISION
                          |
                          v
                       REVIEWER
```

## Project Structure

```text
AgentFlow-AI/
│
├── agents/
│   ├── supervisor.py
│   ├── researcher.py
│   ├── analyst.py
│   ├── writer.py
│   └── reviewer.py
│
├── workflow/
│   ├── state.py
│   └── graph.py
│
├── tools/
│   ├── search_tool.py
│   └── pdf_reader.py
│
├── services/
│   ├── llm_service.py
│   ├── vector_store.py
│   └── report_service.py
│
├── utils/
│   ├── config.py
│   └── logger.py
│
├── web/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── tests/
├── data/
├── generated_reports/
├── app.py
├── server.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.11 or 3.12
- Git
- Groq API Key
- Tavily API Key
- Google Gemini API Key (if using Gemini)

### 1. Clone the Repository

```bash
git clone https://github.com/shrawani07/AgentFlow-AI.git
cd AgentFlow-AI
```

### 2. Create a Virtual Environment

```powershell
py -3.12 -m venv .venv
```

### 3. Activate Virtual Environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using the provided example:

```powershell
Copy-Item .env.example .env
```

Add your required API keys and model configuration according to `utils/config.py`.

API key resources:

- Groq: https://console.groq.com/keys
- Tavily: https://app.tavily.com/
- Google Gemini: https://aistudio.google.com/apikey

Never upload your actual `.env` file to GitHub.

### 6. Run the Application

```bash
python server.py
```

Open your browser:

http://127.0.0.1:8000

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/research` | Starts a research workflow |
| GET | `/api/report/{run_id}` | Downloads the generated PDF report |
| GET | `/` | Serves the frontend |

The research endpoint supports multipart form data and streams agent execution updates using NDJSON.

Supported research modes:

- Web
- PDF
- Combined

## Example Research Queries

- Compare LangChain, LlamaIndex, and CrewAI for enterprise AI applications.
- Analyze recent developments in Generative AI.
- Research the advantages and limitations of Retrieval-Augmented Generation.
- Summarize the risks and key findings described in an uploaded PDF.

## Testing

Run the test suite:

```bash
python -m pytest
```

## Deployment

### Backend and Frontend

The FastAPI application serves the HTML, CSS, and JavaScript frontend directly.

The complete application can be deployed as a Python web service using Render or another platform supporting FastAPI.

Deployment requirements:

- Install dependencies from `requirements.txt`.
- Configure required API keys as environment variables.
- Start the application using a production ASGI server.
- Configure the service to listen on the platform-provided port.
- Ensure persistent storage is configured if reports or vector indexes need to survive restarts.

### Vercel Alternative

The static frontend can also be deployed separately on Vercel, while the FastAPI backend runs on Render or Railway.

The frontend API configuration must point to the deployed backend URL.

## Limitations

- AI-generated reviews do not guarantee factual correctness.
- PDF extraction does not currently support OCR for scanned documents.
- Report fonts may have limited support for non-Latin scripts.
- Research quality depends on the availability and reliability of external sources.
- Report metadata is stored in application memory and may not survive server restarts.

## Future Improvements

- Persistent report and research history.
- Persistent vector database storage.
- Parallel agent execution.
- Improved source verification.
- Multilingual PDF report generation.
- User authentication and access control.
- Advanced agent monitoring and analytics.

## Author

**Shrawani Gongshe**

GitHub: https://github.com/shrawani07

Project: https://github.com/shrawani07/AgentFlow-AI
