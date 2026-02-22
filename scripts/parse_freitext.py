#!/usr/bin/env python3
import re
from decimal import Decimal


def _norm_unit(unit: str | None) -> str:
    u = (unit or "Stk").lower().strip()
    if u in {"h", "std", "stunden"}:
        return "Std"
    if u in {"x", "stk", "stück", "stueck"}:
        return "Stk"
    return u.title() if u else "Stk"


def _to_decimal(txt: str) -> Decimal:
    return Decimal(txt.replace(".", "").replace(",", ".")) if "," in txt and txt.count(",") == 1 and txt.count(".") >= 1 else Decimal(txt.replace(",", "."))


def parse_text(text: str) -> dict:
    t = " ".join(text.strip().split())
    lower = t.lower()

    document_type = "angebot" if "angebot" in lower else "rechnung"

    customer = {}
    m_name = re.search(r"\ban\s+([A-ZÄÖÜ][\wÄÖÜäöüß\-]+(?:\s+[A-ZÄÖÜ][\wÄÖÜäöüß\-]+)+)", t)
    if m_name:
        customer["name"] = m_name.group(1).strip()

    items = []

    # Muster 1: "1x Webentwicklung à 10000"
    p1 = re.compile(
        r"(?P<qty>\d+[\.,]?\d*)\s*(?P<unit>x|h|std|stunden|stk)?\s+(?P<desc>[A-Za-zÄÖÜäöüß0-9\-\s]{2,}?)\s*(?:à|a|@)\s*(?P<price>\d+[\.,]?\d*)",
        re.IGNORECASE,
    )
    for m in p1.finditer(t):
        desc = " ".join(m.group("desc").split()).strip(" ,.;:-")
        if not desc:
            continue
        items.append(
            {
                "description": desc,
                "quantity": str(_to_decimal(m.group("qty"))),
                "unit": _norm_unit(m.group("unit")),
                "unit_price": str(_to_decimal(m.group("price"))),
            }
        )

    # Muster 2: "Webentwicklung 1x à 10000"
    if not items:
        p2 = re.compile(
            r"(?P<desc>[A-Za-zÄÖÜäöüß0-9\-\s]{2,}?)\s+(?P<qty>\d+[\.,]?\d*)\s*(?P<unit>x|h|std|stunden|stk)?\s*(?:à|a|@)\s*(?P<price>\d+[\.,]?\d*)",
            re.IGNORECASE,
        )
        for m in p2.finditer(t):
            desc = " ".join(m.group("desc").split()).strip(" ,.;:-")
            desc = re.sub(r"^(angebot|rechnung)\s+an\s+[A-Za-zÄÖÜäöüß\-\s]+,?\s*", "", desc, flags=re.IGNORECASE)
            if not desc:
                continue
            items.append(
                {
                    "description": desc,
                    "quantity": str(_to_decimal(m.group("qty"))),
                    "unit": _norm_unit(m.group("unit")),
                    "unit_price": str(_to_decimal(m.group("price"))),
                }
            )

    payment_due_days = 14
    m_due = re.search(r"(\d{1,2})\s*tage?n", lower)
    if m_due:
        payment_due_days = int(m_due.group(1))

    return {
        "document_type": document_type,
        "customer": customer,
        "items": items,
        "payment_due_days": payment_due_days,
    }
