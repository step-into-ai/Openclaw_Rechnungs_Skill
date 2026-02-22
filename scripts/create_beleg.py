#!/usr/bin/env python3
import argparse
import html
from datetime import date, timedelta, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from numbering import next_number
from parse_freitext import parse_text
from validate_data import missing_fields
from db_interface import get_customer, get_article

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
OUT = BASE / "output"
TPL = BASE / "assets" / "templates"


def require_onboarding():
    done = DATA / "onboarding.done"
    company = DATA / "company.yml"
    if done.exists() and company.exists():
        return
    print("❌ Skill ist noch nicht onboarded.")
    print("Bitte zuerst ausführen: python3 scripts/onboarding.py")
    raise SystemExit(3)


def load_simple_yaml(path: Path) -> dict:
    data = {}
    if not path.exists():
        return data
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def enrich_from_db(doc: dict):
    # Optional, only when defaults.yml enables DB enrichment.
    cname = str(doc.get("customer", {}).get("name", "")).strip()
    if cname and not doc.get("customer", {}).get("address"):
        c = get_customer(cname)
        if c:
            doc.setdefault("customer", {})
            doc["customer"].setdefault("name", c.get("name", cname))
            if c.get("address"):
                doc["customer"]["address"] = c["address"]

    if not doc.get("items"):
        hit = get_article("default")
        if hit:
            doc["items"] = [{
                "description": hit.get("description", "Leistung"),
                "quantity": str(hit.get("quantity", 1)),
                "unit": hit.get("unit", "Stk"),
                "unit_price": str(hit.get("unit_price", "0")),
            }]


def ask_missing(doc: dict):
    prompt_map = {
        "customer.name": "Vollständiger Kundenname fehlt (z. B. Max Mustermann): ",
        "customer.address": "Kundenadresse fehlt: ",
        "service_date": "Datum fehlt (dd.mm.yyyy oder yyyy-mm-dd): ",
    }

    while True:
        missing = missing_fields(doc)
        if not missing:
            print("✅ Alles vollständig. Beleg wird erstellt.")
            return

        key, label = missing[0]

        if key == "items":
            print("Es fehlt mindestens eine Position.")
            desc = input("Beschreibung Position: ").strip()
            qty = input("Menge (z.B. 1): ").strip() or "1"
            unit = input("Einheit (Std/Stk): ").strip() or "Stk"
            price = input("Einzelpreis EUR: ").strip() or "0"
            doc.setdefault("items", []).append(
                {"description": desc, "quantity": qty, "unit": unit, "unit_price": price}
            )
            continue

        if key.startswith("items."):
            parts = key.split(".")
            idx = int(parts[1]) - 1
            field = parts[2]
            while len(doc.get("items", [])) <= idx:
                doc.setdefault("items", []).append({"description": "", "quantity": "1", "unit": "Stk", "unit_price": "0"})
            ask = {
                "description": f"{label} fehlt: ",
                "quantity": f"{label} fehlt: ",
                "unit_price": f"{label} fehlt: ",
            }.get(field, f"{label} fehlt: ")
            val = input(ask).strip()
            doc["items"][idx][field] = val
            if field == "description" and not doc["items"][idx].get("unit"):
                doc["items"][idx]["unit"] = "Stk"
            continue

        value = input(prompt_map.get(key, f"{label} fehlt. Bitte eingeben: ")).strip()
        if "." in key:
            a, b = key.split(".", 1)
            doc.setdefault(a, {})[b] = value
        else:
            doc[key] = value

        # Wenn nur ein Wort im Namen steht, freundlich nach vollständigem Namen fragen
        cname = str(doc.get("customer", {}).get("name", "")).strip()
        if cname and len(cname.split()) == 1:
            full = input("Für professionelle Belege besser vollständiger Name. Ergänzen? (Enter = beibehalten): ").strip()
            if full:
                doc["customer"]["name"] = full


def money(x: Decimal) -> str:
    return f"{x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}"


def format_date_de(value: str) -> str:
    v = (value or "").strip()
    if not v:
        return v
    if "." in v and len(v.split(".")) == 3:
        return v
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(v, fmt).strftime("%d.%m.%Y")
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(v).strftime("%d.%m.%Y")
    except ValueError:
        return v


def calc_totals(doc: dict, tax_percent: Decimal):
    subtotal = Decimal("0")
    for it in doc["items"]:
        q = Decimal(str(it["quantity"]).replace(",", "."))
        p = Decimal(str(it["unit_price"]).replace(",", "."))
        line = (q * p).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        it["line_total"] = money(line)
        subtotal += line
    tax = (subtotal * tax_percent / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = subtotal + tax
    return money(subtotal), money(tax), money(total)


def render_html(doc: dict, out_html: Path, company: dict):
    css = (TPL / "premium.css").read_text(encoding="utf-8")

    rows = "".join(
        (
            "<tr>"
            f"<td class='pos'>{html.escape(i.get('description') or 'Leistung')}</td>"
            f"<td>{html.escape(str(i['quantity']))} {html.escape(i['unit'])}</td>"
            f"<td>{html.escape(str(i['unit_price']))} €</td>"
            f"<td>{html.escape(i['line_total'])} €</td>"
            "</tr>"
        )
        for i in doc["items"]
    )

    is_offer = doc["document_type"] == "angebot"
    due_label = "Fällig am"
    date_label = "Datum" if is_offer else "Leistungsdatum"

    intro = (
        "Vielen Dank für Ihre Anfrage. Nachfolgend erhalten Sie unser Angebot für die gewünschten Leistungen."
        if is_offer
        else "Vielen Dank für die gute Zusammenarbeit. Nachfolgend finden Sie die Abrechnung der erbrachten Leistungen."
    )
    scope = (
        "Leistungsumfang gemäß besprochener Anforderungen und abgestimmtem Projektziel."
        if is_offer
        else "Bitte überweisen Sie den Rechnungsbetrag innerhalb des angegebenen Zahlungsziels."
    )

    info_box = (
        f"""
        <div class='info-grid'>
          <div><span>Angebotsgültigkeit</span><strong>{doc['due_date']}</strong></div>
          <div><span>Ansprechpartner</span><strong>{html.escape(company.get('name', 'DEMO Firma'))}</strong></div>
          <div><span>Zahlungsbedingungen</span><strong>{doc.get('payment_due_days', 14)} Tage netto</strong></div>
        </div>
        """
        if is_offer
        else f"""
        <div class='info-grid'>
          <div><span>Rechnungsdatum</span><strong>{doc['issue_date']}</strong></div>
          <div><span>Zahlungsziel</span><strong>{doc.get('payment_due_days', 14)} Tage</strong></div>
          <div><span>Rechnungsnummer</span><strong>{doc['number']}</strong></div>
        </div>
        """
    )

    meta_right = (
        f"<p><strong>{date_label}</strong><br>{doc['service_date']}</p>"
        if is_offer
        else f"<p><strong>{date_label}</strong><br>{doc['service_date']}<br><strong>{due_label}</strong><br>{doc['due_date']}</p>"
    )

    logo_src = company.get("logo_path", "assets/logo-placeholder.svg")

    html_text = f"""
<!doctype html>
<html>
<head>
  <meta charset='utf-8'>
  <style>{css}</style>
</head>
<body>
  <div class='page'>
    <header class='header'>
      <img src='../{logo_src}' class='logo' alt='Logo'>
      <div class='head-right'>
        <h1>{doc['document_type'].title()}</h1>
        <p class='doc-no'>{doc['number']}</p>
      </div>
    </header>

    <section class='meta card'>
      <p><strong>Kunde</strong><br>{html.escape(doc['customer']['name'])}<br>{html.escape(doc['customer']['address'])}</p>
      {meta_right}
    </section>

    <section class='card'>
      <p class='intro'>{html.escape(intro)}</p>
      <p class='scope'>{html.escape(scope)}</p>
    </section>

    {info_box}

    <table>
      <thead>
        <tr><th>Position</th><th>Menge</th><th>EP</th><th>Gesamt</th></tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>

    <div class='totals card'>
      <p>Zwischensumme <strong>{doc['subtotal']} €</strong></p>
      <p>USt <strong>{doc['tax']} €</strong></p>
      <p class='grand'>Gesamtbetrag <strong>{doc['total']} €</strong></p>
    </div>

    <p class='hint'>{html.escape(doc['legal_text'])}</p>
  </div>

  <footer>{html.escape(doc['footer'])}</footer>
</body>
</html>
"""
    out_html.write_text(html_text, encoding="utf-8")


def try_pdf_from_html(html_path: Path, pdf_path: Path) -> bool:
    try:
        from weasyprint import HTML  # type: ignore

        HTML(filename=str(html_path), base_url=str(BASE)).write_pdf(str(pdf_path))
        return True
    except Exception:
        pass

    try:
        from reportlab.pdfgen import canvas  # type: ignore

        c = canvas.Canvas(str(pdf_path))
        c.setFont("Helvetica", 10)
        y = 800
        for line in html_path.read_text(encoding="utf-8").splitlines():
            c.drawString(40, y, line[:110])
            y -= 12
            if y < 50:
                c.showPage()
                y = 800
        c.save()
        return True
    except Exception:
        return False


def slugify(name: str) -> str:
    s = name.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    for ch in [" ", "/", "\\", ",", "."]:
        s = s.replace(ch, "-")
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")


def main():
    ap = argparse.ArgumentParser(description="Angebot/Rechnung aus Freitext erzeugen")
    ap.add_argument("--text", required=True, help="Freitextbeschreibung des Belegs")
    ap.add_argument("--interactive", action="store_true", help="Fehlende Felder im Terminal nachfragen")
    args = ap.parse_args()

    require_onboarding()

    defaults = load_simple_yaml(DATA / "defaults.yml")
    company = load_simple_yaml(DATA / "company.yml")
    if not company:
        company = load_simple_yaml(DATA / "demo-company.yml")

    doc = parse_text(args.text)
    enrich_from_db(doc)

    initial_missing = missing_fields(doc)
    if initial_missing and not args.interactive:
        print("❌ Fehlende Pflichtfelder. Bitte erst Rückfragen klären:")
        for key, label in initial_missing:
            print(f"- {label} ({key})")
        print("Tipp: Entweder Daten ergänzen oder mit --interactive starten.")
        raise SystemExit(2)

    ask_missing(doc)
    print(f"Typ: {doc.get('document_type','rechnung').title()} | Kunde: {doc.get('customer',{}).get('name','-')} | Positionen: {len(doc.get('items', []))}")

    tax_mode_default = defaults.get("tax_mode_default", "kleinunternehmer")
    tax_default_percent = Decimal(defaults.get("tax_default_percent", "19"))
    payment_due_days_default = int(defaults.get("payment_due_days", "14"))

    tax_mode = (
        input("Steuermodus [kleinunternehmer/reverse-charge/innergemeinschaftlich] (Enter=kleinunternehmer): ").strip()
        or tax_mode_default
    )
    tax_percent = Decimal("0") if tax_mode == "kleinunternehmer" else tax_default_percent

    number = next_number(DATA / "counters.json", doc["document_type"])
    doc["number"] = number

    today = date.today()
    doc["issue_date"] = format_date_de(str(today))
    due_days = int(doc.get("payment_due_days") or payment_due_days_default)
    doc["due_date"] = format_date_de(str(today + timedelta(days=due_days)))
    if doc.get("service_date"):
        doc["service_date"] = format_date_de(doc["service_date"])

    subtotal, tax, total = calc_totals(doc, tax_percent)
    doc["subtotal"], doc["tax"], doc["total"] = subtotal, tax, total

    doc["footer"] = company.get(
        "footer",
        "DEMO-DATEN – Bitte demo-company.yml anpassen (Firma, Adresse, IBAN, Kontakt)",
    )
    doc["legal_text"] = (
        company.get("small_business_notice", "Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.")
        if tax_mode == "kleinunternehmer"
        else "Umsatzsteuer laut gewähltem Steuermodus berücksichtigt."
    )

    OUT.mkdir(parents=True, exist_ok=True)
    slug = slugify(doc["customer"]["name"])
    html_path = OUT / f"{doc['document_type']}_{number}_{slug}.html"
    pdf_path = OUT / f"{doc['document_type']}_{number}_{slug}.pdf"

    render_html(doc, html_path, company)
    if try_pdf_from_html(html_path, pdf_path):
        print(f"PDF erstellt: {pdf_path}")
    else:
        print(f"Kein PDF-Renderer installiert. HTML erstellt: {html_path}")
        print("Installiere z.B. weasyprint, um direkt PDF zu erzeugen.")


if __name__ == "__main__":
    main()
