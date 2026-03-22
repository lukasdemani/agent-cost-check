# agent-cost-check

CLI tool that estimates whether building an AI agent is worth it — before you write any code.

## What it does

Takes a structured task profile (what you want to automate, how often, labor cost) and returns a comparison table: AI Agent vs. Traditional Script vs. Manual Work. One LLM call, no server, no state.

## Architecture

Four modules in a pipeline:
- `cli.py` — argparse + questionary prompts, `--profile` and `--save` flags
- `estimator.py` — single call to claude-haiku-4-5-20251001, returns raw JSON
- `validator.py` — pydantic validation + one retry on schema failure
- `renderer.py` — rich table, monthly projection, reasoning summary

## Running

```bash
pip install -e .
export ANTHROPIC_API_KEY=...
agent-cost-check
```

## Tests

```bash
pip install pytest pytest-mock
pytest tests/ -v
```

## Key rules
- The LLM is called exactly once (plus one retry on failure)
- `docs/` is gitignored — internal planning only
- No persistent state, no config files, no server
