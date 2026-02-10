# Project Catalyst Backend

FastAPI backend for medical device signal processing with AI compliance auditing.

## Setup

### Prerequisites
- Python 3.11+
- Poetry (recommended) or pip

### Installation

```bash
# Using Poetry (recommended)
poetry install

# Or using pip
pip install -r requirements.txt
```

### Generate Sample Data

```bash
python generate_sample_data.py
```

This creates:
- `data/sample_gait_normal.csv`: Clean signal for baseline testing
- `data/sample_gait_high_noise.csv`: Noisy signal to trigger compliance warnings

### Run Server

```bash
# Development mode
uvicorn app.main:app --reload --port 8000

# Or with Poetry
poetry run uvicorn app.main:app --reload --port 8000
```

API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health

## API Endpoints

### POST /api/analyze
Upload CSV file for signal analysis
- **Input**: CSV file with `acc_x`, `acc_y`, `acc_z` columns
- **Returns**: `task_id` for status polling

### GET /api/status/{task_id}
Poll analysis status
- **Returns**: Progress, reflection logs, and results

## Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic schemas
│   └── agents/
│       ├── alpha.py         # Signal processing agent
│       ├── sigma.py         # Compliance auditor
│       └── workflow.py      # LangGraph orchestration
├── data/                    # Sample CSV files
├── resources/               # ISO/FDA regulation files
└── pyproject.toml           # Dependencies
```

## Key Features

✅ **Async Processing**: Background tasks prevent API timeout  
✅ **Reflection Loop**: Alpha ↔ Sigma iterative refinement (max 3 cycles)  
✅ **Human-in-the-loop**: Escalates to manual review after 3 rejections  
✅ **Tiered Compute**: Uses Sonnet (fast) for Alpha, Opus (reasoning) for Sigma  
✅ **FDA Compliance**: Immutable audit logs per 21 CFR Part 11

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html
```

## Environment Variables

Create `.env` file:
```bash
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here  # Optional
```
