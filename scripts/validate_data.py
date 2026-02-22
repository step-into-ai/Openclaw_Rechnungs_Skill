#!/usr/bin/env python3
from decimal import Decimal

BASE_REQUIRED = [
    ("customer.name", "Vollständiger Kundenname"),
    ("customer.address", "Kundenadresse"),
    ("service_date", "Datum"),
]

DOC_REQUIRED = {
    "angebot": BASE_REQUIRED,
    "rechnung": BASE_REQUIRED,
}


def get_nested(data, path):
    cur = data
    for part in path.split('.'):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _item_errors(items: list) -> list:
    errs = []
    if not items:
        errs.append(("items", "Mindestens eine Position"))
        return errs

    for idx, item in enumerate(items, start=1):
        if not str(item.get("description", "")).strip():
            errs.append((f"items.{idx}.description", f"Positionsbeschreibung #{idx}"))
        try:
            qty = Decimal(str(item.get("quantity", "0")).replace(",", "."))
            if qty <= 0:
                errs.append((f"items.{idx}.quantity", f"Menge > 0 für Position #{idx}"))
        except Exception:
            errs.append((f"items.{idx}.quantity", f"Gültige Menge für Position #{idx}"))

        try:
            price = Decimal(str(item.get("unit_price", "0")).replace(",", "."))
            if price <= 0:
                errs.append((f"items.{idx}.unit_price", f"Einzelpreis > 0 für Position #{idx}"))
        except Exception:
            errs.append((f"items.{idx}.unit_price", f"Gültiger Einzelpreis für Position #{idx}"))
    return errs


def missing_fields(data: dict):
    doc_type = data.get("document_type", "rechnung")
    required = DOC_REQUIRED.get(doc_type, BASE_REQUIRED)

    out = []
    for key, label in required:
        val = get_nested(data, key)
        if val is None or val == "" or val == []:
            out.append((key, label))

    out.extend(_item_errors(data.get("items", [])))
    return out
