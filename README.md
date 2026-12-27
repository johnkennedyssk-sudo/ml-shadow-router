```markdown
# ML Shadow Router

Deterministic shadow-traffic evaluation harness for comparing baseline and candidate ML models before promotion. Replays recorded requests across both models, validates prediction and report contracts with Pydantic, and gates CI/CD on label disagreement, p95 latency, and cost ratios.

---

## Overview

Offline accuracy metrics rarely catch production regressions in latency, spend, or decision shifts. `ml-shadow-router` provides a reproducible, zero-external-service replay pipeline to:

- Enforce strict Pydantic schemas for per-request predictions and aggregate shadow reports (`src/router/schemas.py`).
- Compute label disagreement rates, candidate p95 latency, and cost delta ratios (`src/router/engine.py`).
- Gate releases on JSON-configured thresholds during replay (`evals/run_shadow_eval.py`, `evals/thresholds.json`).
- Run linting (`ruff`), unit tests (`pytest`), and threshold checks in GitHub Actions (`.github/workflows/ci.yml`).

---

## Architecture

| Component | Responsibility |
| --- | --- |
| `src/router/schemas.py` | Pydantic models (`PredictionRecord`, `ShadowReport`) with range and non-empty validation |
| `src/router/engine.py` | Shadow replay loop (`evaluate_shadow_traffic`) and `percentile_95` latency helper |
| `tests/test_router.py` | Unit tests verifying disagreement rate, p95 latency, and cost delta math |
| `data/shadow_requests.jsonl` | Sample JSONL traffic fixture with request IDs and feature payloads |
| `evals/thresholds.json` | CI gate thresholds (`max_disagreement_rate`, `max_candidate_p95_latency_ms`, `max_cost_delta_ratio`) |
| `evals/run_shadow_eval.py` | CLI evaluation runner emitting JSON reports and exiting non-zero on gate breaches |
| `.github/workflows/ci.yml` | Automated Python 3.12 CI pipeline for `ruff`, `pytest`, and thresholded evals |

---

## Quickstart

```bash
git clone git@github.com:johnkennedyshankerannolla/ml-shadow-router.git
cd ml-shadow-router

python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"

```

---

## Running Checks & Evals

```bash
ruff check src tests evals
pytest -q
PYTHONPATH=. python evals/run_shadow_eval.py --check-thresholds evals/thresholds.json

```

Example output:

```json
{
  "total_requests": 4,
  "disagreement_rate": 0.25,
  "candidate_p95_latency_ms": 24.0,
  "cost_delta_ratio": 2.0
}

```

---

## Shadow Thresholds & CI Gates

Default evaluation thresholds in `evals/thresholds.json`:

* `max_disagreement_rate`: `0.5` (ceiling on label divergence between baseline and candidate)
* `max_candidate_p95_latency_ms`: `100.0` (ceiling on candidate p95 response time)
* `max_cost_delta_ratio`: `2.5` (ceiling on `candidate_cost / baseline_cost`, defaulting to `1.0` when baseline cost is `0.0`)

---

## Engineering Notes

* **Deterministic replay:** Decouples evaluation logic from live infrastructure via `ModelFn` callables so CI remains repeatable.
* **Edge-case safety:** Handles empty request batches with zeroed reports and computes nearest-rank p95 with `math.ceil`.
* **Repo hygiene:** Pull with `git pull --rebase` locally after saving this README on GitHub so `main` stays in sync.

```

```
