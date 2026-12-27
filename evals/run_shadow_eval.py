import argparse
import json
import sys
from pathlib import Path

from src.router.engine import evaluate_shadow_traffic
from src.router.schemas import PredictionRecord


def baseline_model(request_id: str, features: dict[str, float]) -> PredictionRecord:
    label = "A" if features.get("x", 0.0) < 3.5 else "B"
    return PredictionRecord(
        request_id=request_id, label=label, confidence=0.85, latency_ms=12.0, cost_usd=0.001
    )


def candidate_model(request_id: str, features: dict[str, float]) -> PredictionRecord:
    label = "A" if features.get("x", 0.0) < 2.5 else "B"
    return PredictionRecord(
        request_id=request_id, label=label, confidence=0.92, latency_ms=24.0, cost_usd=0.002
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-thresholds", type=Path)
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in Path("data/shadow_requests.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    requests = [(row["request_id"], row["features"]) for row in rows]
    report = evaluate_shadow_traffic(requests, baseline_model, candidate_model)
    print(report.model_dump_json())

    if args.check_thresholds:
        gates = json.loads(args.check_thresholds.read_text(encoding="utf-8"))
        if (
            report.disagreement_rate > gates["max_disagreement_rate"]
            or report.candidate_p95_latency_ms > gates["max_candidate_p95_latency_ms"]
            or report.cost_delta_ratio > gates["max_cost_delta_ratio"]
        ):
            sys.exit(1)


if __name__ == "__main__":
    main()
