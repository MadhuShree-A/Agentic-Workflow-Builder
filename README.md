# Agentic Workflow Builder

A web application for creating and running multi-step AI workflows. Each step calls an LLM via Unbound API, validates the output using completion criteria, and passes relevant context to the next step automatically.

## Features

- **Workflow Management**: Create, save, load, and delete workflows
- **Multi-Step Workflows**: Add multiple ordered steps with drag-to-reorder
- **LLM Integration**: Uses Unbound API with models: kimi-k2p5, kimi-k2-instruct-0905
- **Completion Criteria**: Validate outputs with Contains Text, Regex Match, JSON Validation, or LLM Judge
- **Context Passing**: Automatic context injection between steps using `{{PREVIOUS_OUTPUT}}`
- **Retry Logic**: Configurable max retries per step
- **Live Execution Tracking**: Real-time status updates and execution logs
- **Execution History**: Review past workflow runs

## Project Structure

```
agentic-workflow-builder/
│
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── core/
│   │   │   ├── config.py        # API keys, settings
│   │   │   └── unbound_client.py# Unbound API wrapper
│   │   ├── db/
│   │   │   ├── database.py      # SQLite connection
│   │   │   ├── models.py        # SQLAlchemy models
│   │   │   └── schemas.py       # Pydantic schemas
│   │   ├── services/
│   │   │   ├── executor.py      # Workflow execution engine
│   │   │   ├── criteria.py      # Completion checks
│   │   │   └── context.py       # Context extraction logic
│   │   ├── routers/
│   │   │   ├── workflows.py     # Workflow CRUD APIs
│   │   │   └── runs.py          # Execution APIs
│   │   └── utils/
│   │       └── logger.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html               # Workflow builder UI
│   ├── styles.css               # Custom styles
│   └── script.js                # API calls & UI logic
│
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.9+
- pip

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Open `frontend/index.html` in a browser, or serve it with a simple HTTP server:
   ```bash
   cd frontend
   python -m http.server 3000
   ```

2. Navigate to `http://localhost:3000` in your browser

## API Endpoints

### Workflows

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/workflows` | Create a new workflow |
| GET | `/workflows` | List all workflows |
| GET | `/workflows/{id}` | Get workflow details |
| PUT | `/workflows/{id}` | Update a workflow |
| DELETE | `/workflows/{id}` | Delete a workflow |

### Runs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/workflows/{id}/run` | Execute a workflow |
| GET | `/runs` | List all runs |
| GET | `/runs/{id}` | Get run details |
| DELETE | `/runs/{id}` | Delete a run |

## Completion Criteria Types

1. **Contains Text**: Check if output contains specified text (case-insensitive)
2. **Regex Match**: Match output against a regex pattern
3. **Valid JSON**: Validate that output is or contains valid JSON
4. **LLM Judge**: Basic validation that response is non-empty (extensible)

## Context Passing

Use `{{PREVIOUS_OUTPUT}}` in your prompts to inject the previous step's output:

```
Based on the following analysis:
{{PREVIOUS_OUTPUT}}

Please summarize the key findings.
```

If no placeholder is used, the previous output is automatically prepended to the prompt.

## Configuration

Edit `backend/app/core/config.py` to change:

- `UNBOUND_API_URL`: The Unbound API endpoint
- `UNBOUND_API_KEY`: Your API key
- `AVAILABLE_MODELS`: List of available LLM models

## Example Workflow

1. **Step 1 - Generate Ideas**
   - Model: kimi-k2p5
   - Prompt: "Generate 5 creative app ideas for productivity"
   - Criteria: Contains "1." (checks for numbered list)

2. **Step 2 - Analyze Best Idea**
   - Model: kimi-k2p5
   - Prompt: "Based on these ideas: {{PREVIOUS_OUTPUT}}\n\nAnalyze the most promising one in detail."
   - Criteria: Regex `\b(market|user|feature)\b` (checks for analysis keywords)

3. **Step 3 - Create JSON Summary**
   - Model: kimi-k2p5
   - Prompt: "Create a JSON summary of this analysis: {{PREVIOUS_OUTPUT}}"
   - Criteria: Valid JSON

## License

MIT License
