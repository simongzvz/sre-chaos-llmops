# Project 6: SRE Chaos Engineering & LLMOps (`sre-chaos-llmops`)

Kontrollierte Fault-Injection (Chaos Engineering) kombiniert mit einem KI-gestützten Incident- & Postmortem-Analyzer (LLMOps) auf Kubernetes.

## Architektur
- **Target API (`target-api`):** FastAPI-Service mit Prometheus-Metriken und Chaos-Endpunkten.
- **Chaos Experiments:** Pod-Kills, HTTP-500-Injektion, Latenz-Spikes und CPU-Lasttests.
- **AI Incident Analyzer (`llmops-analyzer`):** Analysiert Logs/Alerts und generiert strukturierte Root-Cause-Hypothesen & Postmortems.
- **Observability:** Prometheus-Metriken für App- *und* LLM-Performance (Latenz, Requests, Errors).

## Projektstruktur
- `app/` – Python/FastAPI Services & Dockerfile
- `chaos/` – Chaos-Experimente & Load-Tests
- `k8s/` – Kubernetes-Manifeste
- `scripts/` – Automatisierungsskripte
- `docs/` – Postmortems & Runbooks
