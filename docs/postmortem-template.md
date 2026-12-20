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
