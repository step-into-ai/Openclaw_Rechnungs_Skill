---
name: beleg-generator
description: Erstelle Angebote und Rechnungen als PDF aus natürlicher Sprache (Deutsch), inklusive aktiver Rückfragen bei fehlenden Pflichtfeldern, automatischer Belegnummern und Demo-Onboarding mit ersetzbaren Firmendaten. Verwende diesen Skill, wenn OpenClaw Belege (Angebot/Rechnung) erstellen, aus Freitext strukturieren oder ein Angebot in eine Rechnung überführen soll.
---

# Beleg Generator

## Quickstart

1. Onboarding einmalig ausführen (Pflicht):
```bash
python3 scripts/onboarding.py
```
2. Beleg aus Freitext erstellen:
```bash
python3 scripts/create_beleg.py --interactive --text "Rechnung an Max Müller, 12h Webdesign à 85 Euro, zahlbar in 14 Tagen"
```
3. Falls Pflichtfelder fehlen, fragt der Skill gezielt nach, bis alles vollständig ist.
4. Ausgabe liegt in `output/`.

## Workflow

1. Freitext parsen (`scripts/parse_freitext.py`)
2. Pflichtfelder prüfen (`scripts/validate_data.py`)
3. Fehlende Infos gezielt nachfragen
4. Nummer vergeben (`scripts/numbering.py`)
5. PDF rendern (WeasyPrint, fallback ReportLab, fallback HTML)

## Defaults

- Sprache: Deutsch
- Währung: EUR
- Zahlungsziel: 14 Tage
- Steuer-Default: 19%
- Modus-Default: kleinunternehmer
- Rundung: kaufmännisch pro Position (ROUND_HALF_UP)

## Wichtige Hinweise

- Onboarding speichert produktive Einstellungen in `data/company.yml` + `data/defaults.yml`.
- `data/demo-company.yml` enthält **nur Beispieldaten**.
- Logo-Placeholder liegt unter `assets/logo-placeholder.svg`.
- Rechtliche Checkliste: `references/legal-de-checklist.md`

## DB-Schnittstellen (offen für später)

- `scripts/db_interface.py` enthält Erweiterungspunkte für:
  - Kunden-Lookup (`get_customer`)
  - Artikel-Lookup (`get_article`)
- Aktivierung über `data/defaults.yml`:
  - `use_db_enrichment: true`
  - `db_provider: sqlite|postgres|api`
  - `db_dsn: ...`
