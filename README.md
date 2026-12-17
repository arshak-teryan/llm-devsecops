# LLM-Gateway: DevSecOps- und Threat-Model-Referenzprojekt

Kleines Referenzprojekt von Arshak Teryan. Es zeigt, wie ein LLM-Gateway mit Sicherheitsmaßnahmen im Code und in der CI-Pipeline abgesichert wird. Das Projekt ist ein eigenes Demonstrationsprojekt und keine Kundenarbeit. Der Modellaufruf ist ein Stub, es werden keine Secrets benötigt.

## Inhalt

| Bereich | Datei |
|---|---|
| Gateway (FastAPI) mit Eingabevalidierung, Rate Limit, Injection-Heuristik, Ausgabe-Redaktion | `app/main.py` |
| Tests der Sicherheitsmaßnahmen | `tests/test_app.py` |
| Threat Model (STRIDE + OWASP Top 10 für LLM-Anwendungen 2025) mit Restrisiken | `docs/threat-model.md` |
| Gehärtetes Container-Image (Non-root, schlank, Healthcheck) | `Dockerfile` |
| Automatische Updates der Abhängigkeiten | `.github/dependabot.yml` |
| CI: Tests, Secret-Scan (gitleaks), SAST (Semgrep), Abhängigkeitsprüfung (pip-audit), Container-Scan (Trivy) | `.github/workflows/ci.yml` |

## Lokal ausführen

```bash
pip install -r requirements-dev.txt
python -m pytest -q
uvicorn app.main:app
```

## Stand der Prüfung

- Tests: 7 von 7 bestanden (lokal, 13.12.2026).
- `pip-audit` auf `requirements.txt`: keine bekannten Schwachstellen (lokal, 13.12.2026).
- Die Jobs für gitleaks, Semgrep und Trivy sowie der Docker-Build laufen erst in GitHub Actions. Ihr Ergebnis steht im Actions-Tab des Repositorys.
- Dependabot hält Python-Pakete, GitHub Actions und das Basis-Image aktuell.

## Bewusste Grenzen

Keine Authentifizierung, kein Audit-Logging, Rate Limit nur im Speicher einer Instanz. Details und Priorisierung stehen im Threat Model.


## Lizenz

MIT, siehe `LICENSE`. Sicherheitshinweise in `SECURITY.md`.
