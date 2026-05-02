from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from .loader import load_document
from .schemas import Invoice, LineItem

FIELD_PATTERNS = {
    "vendor": re.compile(r"(?im)^(?:vendor|supplier|fournisseur)\s*:\s*(?P<value>.+)$"),
    "date": re.compile(r"(?im)^(?:date|invoice date|date facture)\s*:\s*(?P<value>\d{4}-\d{2}-\d{2})$"),
    "amount": re.compile(r"(?im)^(?:total|amount|montant)\s*:\s*(?P<value>[0-9]+(?:[.,][0-9]{1,2})?)"),
    "currency": re.compile(r"(?im)^(?:currency|devise)\s*:\s*(?P<value>[A-Z]{3})$"),
}

LINE_RE = re.compile(
    r"(?im)^item\s*:\s*(?P<description>.+?)\s*\|\s*"
    r"qty\s*:\s*(?P<quantity>[0-9]+(?:[.,][0-9]+)?)\s*\|\s*"
    r"unit\s*:\s*(?P<unit>[0-9]+(?:[.,][0-9]{1,2})?)\s*\|\s*"
    r"total\s*:\s*(?P<total>[0-9]+(?:[.,][0-9]{1,2})?)$"
)


def extract_file(path: Path, schema: str) -> Invoice:
    return extract_text(load_document(path), schema)


def extract_text(text: str, schema: str) -> Invoice:
    if schema != "invoice":
        raise ValueError(f"Unsupported schema: {schema}")

    fields = {name: _field(text, pattern) for name, pattern in FIELD_PATTERNS.items()}
    line_items = _line_items(text)
    confidence = _confidence(fields, line_items)
    invoice = Invoice(
        vendor=fields["vendor"] or "Unknown vendor",
        amount=_money(fields["amount"] or "0"),
        date=date.fromisoformat(fields["date"] or "1970-01-01"),
        currency=(fields["currency"] or "EUR").upper(),
        line_items=line_items or [LineItem(description="Unclassified item", quantity=1, unit_price=0, total=0)],
        confidence=confidence,
    )
    return invoice


def _field(text: str, pattern: re.Pattern[str]) -> str | None:
    match = pattern.search(text)
    if not match:
        return None
    return match.group("value").strip()


def _line_items(text: str) -> list[LineItem]:
    items: list[LineItem] = []
    for match in LINE_RE.finditer(text):
        items.append(
            LineItem(
                description=match.group("description").strip(),
                quantity=_money(match.group("quantity")),
                unit_price=_money(match.group("unit")),
                total=_money(match.group("total")),
            )
        )
    return items


def _money(raw: str) -> float:
    return float(raw.replace(",", "."))


def _confidence(fields: dict[str, str | None], line_items: list[LineItem]) -> float:
    required_score = sum(1 for key in ("vendor", "date", "amount") if fields.get(key)) / 3
    line_score = 1.0 if line_items else 0.0
    total_consistency = _total_consistency(fields.get("amount"), line_items)
    return round((0.65 * required_score) + (0.2 * line_score) + (0.15 * total_consistency), 4)


def _total_consistency(amount: str | None, line_items: list[LineItem]) -> float:
    if not amount or not line_items:
        return 0.0
    expected = _money(amount)
    actual = sum(item.total for item in line_items)
    return 1.0 if abs(expected - actual) < 0.01 else max(0.0, 1 - abs(expected - actual) / max(expected, 1))
