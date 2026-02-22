#!/usr/bin/env python3
import json
from datetime import datetime
from pathlib import Path


def next_number(counter_file: Path, doc_type: str) -> str:
    year = str(datetime.now().year)
    prefix = "RE" if doc_type == "rechnung" else "AN"

    if counter_file.exists():
        data = json.loads(counter_file.read_text(encoding="utf-8"))
    else:
        data = {}

    data.setdefault(year, {}).setdefault(prefix, 0)
    data[year][prefix] += 1
    n = data[year][prefix]

    counter_file.parent.mkdir(parents=True, exist_ok=True)
    counter_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return f"{prefix}-{year}-{n:04d}"
