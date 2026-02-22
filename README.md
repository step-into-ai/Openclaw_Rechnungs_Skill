# Beleg-Generator Skill (OpenClaw)

Erzeugt **Angebote** und **Rechnungen** als PDF aus natürlicher Sprache (Deutsch), mit Pflichtfeld-Checks, Rückfragen und professionellem Layout.

## Was der Skill kann

- Angebot + Rechnung aus Freitext
- Rückfragen bei fehlenden Pflichtfeldern
- Pflichtfeld-Validierung pro Position (Beschreibung, Menge > 0, Preis > 0)
- Deutsches Datumsformat (`dd.mm.yyyy`)
- Automatische Nummernkreise (`AN-YYYY-0001`, `RE-YYYY-0001`)
- PDF-Rendering (WeasyPrint, fallback ReportLab)
- Onboarding für Firmen-/Steuer-/Logo-/Default-Einstellungen
- Offene DB-Schnittstellen für spätere Kunden-/Artikel-Lookups

## Wichtige Struktur

- `SKILL.md` → Skill-Metadaten + Agent-Anleitung
- `scripts/onboarding.py` → Erstkonfiguration (Pflicht)
- `scripts/create_beleg.py` → Hauptgenerator
- `scripts/validate_data.py` → Pflichtfeld-/Positionsprüfung
- `scripts/parse_freitext.py` → Freitext-Parsing
- `scripts/db_interface.py` → DB-Erweiterungspunkte (optional)
- `data/defaults.yml` → globale Defaults / Feature Flags
- `data/counters.json` → laufende Nummernstände
- `assets/templates/` → Layout/CSS

## First Run (wichtig)

1. Onboarding ausführen:
```bash
python3 scripts/onboarding.py
```

2. Danach Beleg erstellen:
```bash
python3 scripts/create_beleg.py --interactive --text "Angebot an Max Mustermann, Webentwicklung 1x à 500, zahlbar in 14 Tagen"
```

> Ohne abgeschlossenes Onboarding blockt der Generator absichtlich.

## Pflichtfelder (beide Dokumenttypen)

- Kundenname (vollständig)
- Kundenadresse
- Datum
- Mindestens eine Position

Pro Position:
- Beschreibung
- Menge (`> 0`)
- Einzelpreis (`> 0`)

## Angebot vs. Rechnung

- **Angebot**: zeigt `Datum` + `Angebotsgültigkeit`
- **Rechnung**: zeigt `Leistungsdatum` + `Fällig am`

## DB-Erweiterung (optional)

In `data/defaults.yml`:

```yml
use_db_enrichment: false
db_provider: none   # sqlite | postgres | api
db_dsn: ""
```

Implementierbar in `scripts/db_interface.py`:
- `get_customer(name)`
- `get_article(query)`

## Hinweise für Maintainer

- Skill ist offline-first gebaut.
- Keine produktiven Secrets ins Repo committen.
- Für Release: keine `company.yml`, kein `onboarding.done`, keine erzeugten PDFs mit ausliefern.
