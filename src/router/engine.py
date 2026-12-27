import math
from collections.abc import Callable

from src.router.schemas import PredictionRecord, ShadowReport

ModelFn = Callable[[str, dict[str, float]], PredictionRecord]


def percentile_95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return float(ordered[idx])


def evaluate_shadow_traffic(
    requests: list[tuple[str, dict[str, float]]],
    baseline_fn: ModelFn,
    candidate_fn: ModelFn,
) -> ShadowReport:
    if not requests:
        return ShadowReport(
            total_requests=0,
            disagreement_rate=0.0,
            candidate_p95_latency_ms=0.0,
            cost_delta_ratio=0.0,
        )

    disagreements = 0
    baseline_cost = 0.0
    candidate_cost = 0.0
    candidate_latencies: list[float] = []

    for request_id, features in requests:
        base_pred = baseline_fn(request_id, features)
        cand_pred = candidate_fn(request_id, features)
        if base_pred.label != cand_pred.label:
            disagreements += 1
        baseline_cost += base_pred.cost_usd
        candidate_cost += cand_pred.cost_usd
        candidate_latencies.append(cand_pred.latency_ms)

    total = len(requests)
    cost_delta = (candidate_cost / baseline_cost) if baseline_cost > 0.0 else 1.0
    return ShadowReport(
        total_requests=total,
        disagreement_rate=disagreements / total,
        candidate_p95_latency_ms=percentile_95(candidate_latencies),
        cost_delta_ratio=cost_delta,
    )
