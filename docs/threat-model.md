# Threat Model: LLM-Gateway (Referenzprojekt)

Stand: 09.12.2026 · Methodik: STRIDE für die Architektur, OWASP Top 10 for LLM Applications (2025) für die LLM-spezifischen Risiken.

## 1. Systemkontext

Client → **Gateway** (`POST /v1/query`) → Modell-Anbieter (im Projekt nur ein Stub).

Vertrauensgrenzen: (a) Internet/Client zu Gateway, (b) Gateway zu Modell-Anbieter, (c) Build-Pipeline zu Laufzeit-Image.

Werte, die geschützt werden: Modell-API-Key, Systemprompt, Verfügbarkeit des Dienstes, Integrität der Antworten, Lieferkette (Abhängigkeiten, Image).

## 2. STRIDE

| Kategorie | Bedrohung | Maßnahme im Projekt | Status |
|---|---|---|---|
| Spoofing | Unbefugter Aufruf | Nicht umgesetzt: Authentifizierung (API-Key oder OIDC) fehlt bewusst im Referenzumfang | offen |
| Tampering | Manipulierte Abhängigkeiten | Gepinnte Versionen, `pip-audit` in CI | umgesetzt |
| Repudiation | Fehlende Nachvollziehbarkeit | Nicht umgesetzt: Audit-Logging ohne Prompt-Inhalte | offen |
| Information Disclosure | Secrets im Code oder in Antworten | Key nur aus Umgebung, `gitleaks` in CI, Ausgabe-Redaktion | umgesetzt |
| Denial of Service | Massenanfragen, überlange Prompts | Rate Limit pro Client, Längenlimit Ein- und Ausgabe | umgesetzt (in-memory, nur eine Instanz) |
| Elevation of Privilege | Ausbruch aus dem Container | Non-root-Nutzer, schlankes Basis-Image, Trivy-Scan | umgesetzt |

## 3. OWASP Top 10 für LLM-Anwendungen (2025)

| ID | Risiko | Relevanz hier | Maßnahme / Lücke |
|---|---|---|---|
| LLM01 | Prompt Injection | hoch | Heuristik für bekannte Muster im Gateway. **Lücke:** Heuristik ist umgehbar; echte Abwehr braucht Trennung von Anweisung und Daten, Rechtebegrenzung und Ausgabeprüfung |
| LLM02 | Offenlegung sensibler Informationen | mittel | Redaktion offensichtlicher Secret-Formate in der Ausgabe. **Lücke:** keine PII-Erkennung |
| LLM03 | Lieferkette | mittel | Pinning, `pip-audit`, Trivy. **Lücke:** keine SBOM-Erzeugung, keine Signatur des Images |
| LLM04 | Data and Model Poisoning | gering | Kein Training und kein RAG im Projekt |
| LLM05 | Unsachgemäße Ausgabeverarbeitung | mittel | Ausgabe wird als reiner Text im JSON geliefert, nie ausgeführt oder als HTML gerendert. Konsumenten müssen das beibehalten |
| LLM06 | Übermäßige Handlungsfähigkeit | gering | Das Gateway hat keine Tools, keine Aktionen |
| LLM07 | Systemprompt-Leck | mittel | Muster für „Systemprompt ausgeben“ werden abgelehnt. **Lücke:** Heuristik; im Systemprompt darf nichts Geheimes stehen |
| LLM08 | Vektor- und Embedding-Schwächen | gering | Kein Vektorspeicher im Projekt |
| LLM09 | Fehlinformation | mittel | Nicht technisch lösbar im Gateway; gehört in Produktdesign und Nutzerhinweise |
| LLM10 | Unbegrenzter Ressourcenverbrauch | hoch | Rate Limit, Eingabelimit, Ausgabelimit. **Lücke:** kein globales Kostenbudget je Mandant |

## 4. Priorisierte Restrisiken

1. Authentifizierung und mandantenbezogene Limits ergänzen (Spoofing, LLM10).
2. Prompt Injection über mehrere Schichten absichern, nicht über Muster allein (LLM01).
3. SBOM und Image-Signatur in die Pipeline aufnehmen (LLM03).
4. Audit-Logging ohne Klartext-Prompts (Repudiation, Datenschutz).

## 5. Grenzen dieses Dokuments

Das Modell beschreibt ein bewusst kleines Referenzsystem. Es ersetzt keine Prüfung eines Produktivsystems. Die Maßnahmen sind im Code und in `.github/workflows/ci.yml` nachvollziehbar, die Tests liegen in `tests/`.
