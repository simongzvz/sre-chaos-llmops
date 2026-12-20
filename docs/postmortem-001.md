# Incident & Chaos Postmortem

- **Datum / Zeitfenster (UTC):**
- **Ausgelöster Alert:** `ChaosApiHighErrorRate` / `ChaosApiDown`
- **Status:** Draft / Verified

## 1. Impact & Symptome
- Betroffene Services / Namespace (`chaos-lab`):
- Beobachtete Fehlerrate / Latenz / HPA-Replicas:

## 2. Timeline
- `T+00m`: Fault Injection aktiviert (`POST /chaos/configure`)
- `T+01m`: Prometheus-Alert / Metrik-Anstieg sichtbar
- `T+02m`: `/analyze` (LLMOps) aufgerufen
- `T+03m`: Reset durchgeführt (`POST /chaos/reset`) & Recovery bestätigt

## 3. Root-Cause-Hypothese & LLMOps-Ausgabe
- Zusammenfassung:

## 4. Action Items (Blameless)
- [ ] Runbook / Alerts nachschärfen
- [ ] Limits & Health-Probes gegenprüfen

## Verifizierter Live-Lauf (Kurzprotokoll)
- Chaos-Konfiguration: `error_rate=0.5`, `latency_ms=250`
- Ergebnis: 3x HTTP 200, 3x HTTP 500; Reset auf `0.0` / `0` erfolgreich
- `/analyze`-Antwort: `provider_used="mock"`, `alert_name="ChaosApiHighErrorRate"`, `analysis_latency_ms=0.02`
- Hinweis: `ServiceMonitor` mangels installierter Prometheus-Operator-CRDs auf dem Minimal-Cluster übersprungen
