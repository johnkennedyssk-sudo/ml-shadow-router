from pydantic import BaseModel, Field


class PredictionRecord(BaseModel):
    request_id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    latency_ms: float = Field(ge=0.0)
    cost_usd: float = Field(ge=0.0)


class ShadowReport(BaseModel):
    total_requests: int = Field(ge=0)
    disagreement_rate: float = Field(ge=0.0, le=1.0)
    candidate_p95_latency_ms: float = Field(ge=0.0)
    cost_delta_ratio: float = Field(ge=0.0)
