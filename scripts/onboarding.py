#!/usr/bin/env python3
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    v = input(f"{prompt}{suffix}: ").strip()
    return v or default


def to_yaml(d: dict) -> str:
    lines = []
    for k, v in d.items():
        txt = str(v).replace('"', "'")
        lines.append(f"{k}: \"{txt}\"")
    return "\n".join(lines) + "\n"


def main():
    DATA.mkdir(parents=True, exist_ok=True)

    print("=== Beleg-Generator Onboarding ===")
    print("Bitte alle Angaben eintragen. Du kannst später alles in data/*.yml anpassen.\n")

    company = {
        "name": ask("Firmenname", "Meine Firma (DEMO)"),
        "address": ask("Firmenadresse", "Musterstraße 1, 12345 Musterstadt"),
        "email": ask("E-Mail", "info@example.com"),
        "phone": ask("Telefon", "+49 000 000000"),
        "website": ask("Website", "https://example.com"),
        "iban": ask("IBAN", "DE02100100101234567891"),
        "bic": ask("BIC", "PBNKDEFFXXX"),
        "tax_id": ask("Steuernummer/USt-IdNr", "DE123456789"),
        "small_business_notice": ask("Text Kleinunternehmer-Hinweis", "Gemäß § 19 UStG wird keine Umsatzsteuer berechnet."),
        "footer": ask("Footer (eine Zeile mit Kerninfos)", "Meine Firma · Musterstraße 1 · info@example.com · +49 000 000000 · IBAN ... · USt-IdNr ..."),
        "logo_path": ask("Logo-Pfad", "assets/logo-placeholder.svg"),
        "logo_position": ask("Logo-Position (links/zentriert/rechts)", "links"),
        "template_style": ask("Template-Stil", "premium"),
    }

    defaults = {
        "currency": ask("Standard-Währung", "EUR"),
        "payment_due_days": ask("Standard-Zahlungsziel in Tagen", "14"),
        "tax_default_percent": ask("Standard-Steuersatz (%)", "19"),
        "tax_mode_default": ask("Standard-Steuermodus (kleinunternehmer/reverse-charge/innergemeinschaftlich)", "kleinunternehmer"),
        "language": "de",
        "invoice_number_format": ask("Rechnungsnummernformat", "RE-{year}-{seq:04d}"),
        "offer_number_format": ask("Angebotsnummernformat", "AN-{year}-{seq:04d}"),
        "use_db_enrichment": ask("DB-Enrichment aktivieren? (true/false)", "false"),
        "db_provider": ask("DB-Provider (none/sqlite/postgres/api)", "none"),
        "db_dsn": ask("DB-DSN / API-URL", ""),
    }

    (DATA / "company.yml").write_text(to_yaml(company), encoding="utf-8")
    (DATA / "defaults.yml").write_text(to_yaml(defaults), encoding="utf-8")
    if not (DATA / "counters.json").exists():
        (DATA / "counters.json").write_text("{}\n", encoding="utf-8")
    (DATA / "onboarding.done").write_text("ok\n", encoding="utf-8")

    print("\n✅ Onboarding abgeschlossen.")
    print("Dateien: data/company.yml, data/defaults.yml, data/counters.json, data/onboarding.done")


if __name__ == "__main__":
    main()
