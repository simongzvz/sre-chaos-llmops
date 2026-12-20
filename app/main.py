import os
import time
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

app = FastAPI(title="sre-chaos-llmops", version="0.1.0")

# Laufzeit-Zustand für kontrollierte Fault-Injection
chaos_state = {
    "error_rate": 0.0,        # 0.0 bis 1.0 (Anteil HTTP 500)
    "latency_ms": 0,          # künstliche Verzögerung in ms
    "cpu_burn_seconds": 0.0,  # CPU-Last pro Request in Sekunden
}

# Einfache Prometheus-Counter im Speicher
metrics = {
    "http_requests_total": 0,
    "http_errors_total": 0,
    "chaos_injections_total": 0,
    "llm_analysis_total": 0,
    "llm_analysis_latency_ms_sum": 0.0,
}


class IncidentPayload(BaseModel):
    alert_name: str = Field(..., examples=["HighErrorRate"])
    namespace: str = Field(default="chaos-lab")
    summary: str = Field(..., examples=["5xx spike on target-api"])
    log_excerpt: str = Field(default="")


class ChaosConfig(BaseModel):
    error_rate: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    latency_ms: Optional[int] = Field(default=None, ge=0, le=10000)
    cpu_burn_seconds: Optional[float] = Field(default=None, ge=0.0, le=5.0)


def _burn_cpu(seconds: float) -> None:
    deadline = time.perf_counter() + seconds
    x = 0
    while time.perf_counter() < deadline:
        x = (x * 1664525 + 1013904223) % 2**32


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "chaos": chaos_state}


@app.get("/")
def root() -> dict:
    metrics["http_requests_total"] += 1

    if chaos_state["latency_ms"] > 0:
        time.sleep(chaos_state["latency_ms"] / 1000.0)

    if chaos_state["cpu_burn_seconds"] > 0:
        _burn_cpu(chaos_state["cpu_burn_seconds"])

    # Deterministischer Modulo-Check statt Zufall für reproduzierbare Tests
    if chaos_state["error_rate"] > 0 and (metrics["http_requests_total"] % max(1, int(1 / chaos_state["error_rate"]))) == 0:
        metrics["http_errors_total"] += 1
        raise HTTPException(status_code=500, detail="Injected chaos 500 error")

    return {"service": "target-api", "status": "healthy"}


@app.post("/chaos/configure")
def configure_chaos(cfg: ChaosConfig) -> dict:
    metrics["chaos_injections_total"] += 1
    if cfg.error_rate is not None:
        chaos_state["error_rate"] = cfg.error_rate
    if cfg.latency_ms is not None:
        chaos_state["latency_ms"] = cfg.latency_ms
    if cfg.cpu_burn_seconds is not None:
        chaos_state["cpu_burn_seconds"] = cfg.cpu_burn_seconds
    return {"status": "updated", "chaos": chaos_state}


@app.post("/chaos/reset")
def reset_chaos() -> dict:
    chaos_state["error_rate"] = 0.0
    chaos_state["latency_ms"] = 0
    chaos_state["cpu_burn_seconds"] = 0.0
    return {"status": "reset", "chaos": chaos_state}


@app.post("/analyze")
def analyze_incident(payload: IncidentPayload) -> dict:
    start = time.perf_counter()
    provider: Literal["mock", "openai", "ollama"] = os.getenv("LLM_PROVIDER", "mock").lower()  # type: ignore[assignment]

    if provider == "mock":
        hypothesis = (
            f"Alert '{payload.alert_name}' in namespace '{payload.namespace}' deutet auf "
            f"erhöhte Fehlerrate, Latenz oder Fault-Injection hin."
        )
        actions = [
            "Prüfe aktive Chaos-Konfiguration über GET /health.",
            "Korreliere 5xx/Latenz-Spikes mit Pod-Restarts und HPA-Events.",
            "Nach Verifikation /chaos/reset ausführen und Postmortem dokumentieren.",
        ]
    else:
        # Platzhalter für echte Provider-Anbindung in einem späteren Schritt
        hypothesis = f"Provider '{provider}' noch nicht aktiviert; Fallback auf Mock-Analyse."
        actions = ["Setze LLM_PROVIDER=mock oder ergänze API-Client mit Timeout & Retry."]

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    metrics["llm_analysis_total"] += 1
    metrics["llm_analysis_latency_ms_sum"] += elapsed_ms

    return {
        "provider_used": "mock" if provider != "mock" else provider,
        "alert_name": payload.alert_name,
        "root_cause_hypothesis": hypothesis,
        "recommended_actions": actions,
        "analysis_latency_ms": round(elapsed_ms, 2),
    }


@app.get("/metrics", response_class=PlainTextResponse)
def get_metrics() -> str:
    lines = [
        "# HELP chaos_http_requests_total Total HTTP requests handled by target-api",
        "# TYPE chaos_http_requests_total counter",
        f"chaos_http_requests_total {metrics['http_requests_total']}",
        "# HELP chaos_http_errors_total Total 5xx responses returned",
        "# TYPE chaos_http_errors_total counter",
        f"chaos_http_errors_total {metrics['http_errors_total']}",
        "# HELP chaos_injections_total Total chaos configuration updates",
        "# TYPE chaos_injections_total counter",
        f"chaos_injections_total {metrics['chaos_injections_total']}",
        "# HELP llmops_analysis_total Total incident analyses executed",
        "# TYPE llmops_analysis_total counter",
        f"llmops_analysis_total {metrics['llm_analysis_total']}",
        "# HELP llmops_analysis_latency_ms_sum Cumulative latency of incident analyses in ms",
        "# TYPE llmops_analysis_latency_ms_sum counter",
        f"llmops_analysis_latency_ms_sum {metrics['llm_analysis_latency_ms_sum']:.2f}",
    ]
    return "\n".join(lines) + "\n"
