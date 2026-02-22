#!/usr/bin/env python3
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]

company = """# DEMO-DATEN – bitte ersetzen
name: Krabben Creative Studio (DEMO)
address: Hafenstraße 12, 20457 Hamburg
email: demo@krabben-studio.de
phone: +49 40 1234567
website: https://example.org
iban: DE02100100101234567891
bic: PBNKDEFFXXX
tax_id: DE123456789
small_business_notice: "Gemäß § 19 UStG wird keine Umsatzsteuer berechnet."
footer: "Krabben Creative Studio · Hafenstraße 12 · 20457 Hamburg · IBAN DE02100100101234567891"
"""

defaults = """currency: EUR
payment_due_days: 14
tax_default_percent: 19
tax_mode_default: kleinunternehmer
language: de
"""


def main():
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "demo-company.yml").write_text(company, encoding="utf-8")
    (data_dir / "defaults.yml").write_text(defaults, encoding="utf-8")
    if not (data_dir / "counters.json").exists():
        (data_dir / "counters.json").write_text("{}\n", encoding="utf-8")
    print("Demo-Daten erstellt in data/")


if __name__ == "__main__":
    main()
