# Datenschema (v1-stable)

## Pflichtfelder (Angebot + Rechnung)

- `document_type`: `angebot` | `rechnung`
- `customer.name`: Vollständiger Name (wenn nur ein Wort erkannt wird, Rückfrage)
- `customer.address`: Vollständige Adresse
- `service_date`: Datum (`dd.mm.yyyy` bevorzugt)
- `items[]`: mindestens eine Position

## Positions-Pflichtfelder

Jede Position muss enthalten:
- `description` (nicht leer)
- `quantity` (numerisch, > 0)
- `unit_price` (numerisch, > 0)
- `unit` (Fallback: `Stk`)

## Berechnete Felder

- `number` (auto: AN-/RE-Nummernkreis pro Jahr)
- `line_total` je Position (kaufmännisch gerundet)
- `subtotal`, `tax`, `total`
- `issue_date`, `due_date`
- `footer`, `legal_text`
