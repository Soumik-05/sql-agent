# AI-Powered ERP Customer Query — SQL Agent (Phase 1, Modular)

Natural-language → SQL → answer, against a dummy ERP dataset. First
building block of the larger multi-agent ERP copilot (SQL Agent + RAG
Agent + Analytics Agent behind an AI Router).

## Project structure

```
erp_sql_agent/
├── erp_sql_agent/            # the package
│   ├── __init__.py
│   ├── config.py             # env vars / settings (Settings dataclass)
│   ├── database.py           # schema, seed data, build_database(), get_database()
│   ├── agent.py               # build_agent(), ask() — the LangChain SQL agent
│   └── sample_questions.py   # reusable test questions
├── data/
│   └── erp.db                 # created by --build-db (not committed)
├── main.py                    # CLI entry point
├── requirements.txt
├── .env.example
└── README.md
```

Each module has one job:
- **config.py** — the only place that reads environment variables
- **database.py** — owns the schema + seed data, and how to connect to it
- **agent.py** — owns how the LLM + SQL toolkit are wired together
- **sample_questions.py** — test data, kept separate from logic
- **main.py** — thin CLI wrapper, no business logic itself

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and paste your GROQ_API_KEY (free key: https://console.groq.com)

python main.py --build-db       # creates data/erp.db
python main.py                  # runs all sample questions
python main.py --ask "What is the status of order number 3?"
```

## Extending it later
- Add `erp_sql_agent/rag_agent.py` for the document/spec-search agent
- Add `erp_sql_agent/analytics_agent.py` for trend/aggregate queries
- Add `erp_sql_agent/router.py` to classify a query and dispatch to the
  right agent (sql / rag / analytics)
- Add `api.py` (FastAPI) exposing a `/query` endpoint that calls the
  router instead of the SQL agent directly
- Swap `data/erp.db` for a real Postgres connection string in
  `config.py` when moving off the dummy dataset

## Troubleshooting
- `GROQ_API_KEY not set` — check your `.env` file is in the project
  root and has the key set
- `FileNotFoundError: No database found` — run `python main.py --build-db` first
- If `create_sql_agent`'s `agent_type="openai-tools"` errors on your
  installed LangChain version, try removing that argument
- Groq model names change over time — check
  https://console.groq.com/docs/models and update `GROQ_MODEL` in `.env`
  if `llama-3.1-70b-versatile` is deprecated
