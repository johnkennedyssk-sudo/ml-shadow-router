from src.router.engine import evaluate_shadow_traffic
from src.router.schemas import PredictionRecord


def test_shadow_metrics_and_disagreement():
    reqs = [("r1", {"x": 1.0}), ("r2", {"x": 2.0})]
    report = evaluate_shadow_traffic(
        reqs,
        baseline_fn=lambda rid, _: PredictionRecord(
            request_id=rid, label="A", confidence=0.9, latency_ms=10.0, cost_usd=0.001
        ),
        candidate_fn=lambda rid, _: PredictionRecord(
            request_id=rid,
            label="B" if rid == "r2" else "A",
            confidence=0.95,
            latency_ms=20.0 if rid == "r2" else 12.0,
            cost_usd=0.002,
        ),
    )
    assert report.total_requests == 2
    assert report.disagreement_rate == 0.5
    assert report.candidate_p95_latency_ms == 20.0
    assert report.cost_delta_ratio == 2.0
