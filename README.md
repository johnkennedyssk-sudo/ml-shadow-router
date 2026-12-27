# ML Shadow Router

Deterministic shadow-traffic evaluator for comparing baseline and candidate ML models across label disagreement, p95 latency, and cost ratio with CI gates.

---

## Architecture

- src/router/schemas.py: Pydantic models for prediction records and shadow reports.
- src/router/engine.py: Shadow evaluation loop and p95 latency calculation.
- evals/run_shadow_eval.py: Replay harness enforcing thresholds from evals/thresholds.json.

---

## Quickstart

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests evals
pytest -q
PYTHONPATH=. python evals/run_shadow_eval.py --check-thresholds evals/thresholds.json
```
