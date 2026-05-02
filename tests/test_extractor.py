from pathlib import Path

from typer.testing import CliRunner

from docstruct.cli import app
from docstruct.extractor import extract_file, extract_text


ROOT = Path(__file__).resolve().parents[1]


def test_extract_invoice_fixture():
    invoice = extract_file(ROOT / "examples" / "invoice.txt", "invoice")

    assert invoice.vendor == "Acme SA"
    assert invoice.amount == 4200.00
    assert str(invoice.date) == "2026-04-15"
    assert invoice.confidence == 1.0
    assert len(invoice.line_items) == 2


def test_extract_text_handles_french_labels():
    invoice = extract_text(
        """Fournisseur: OCP Services
Date facture: 2026-04-30
Devise: EUR
Item: Audit documentaire | Qty: 1 | Unit: 900.00 | Total: 900.00
Montant: 900.00
""",
        "invoice",
    )

    assert invoice.vendor == "OCP Services"
    assert invoice.confidence == 1.0


def test_cli_outputs_invoice_json():
    result = CliRunner().invoke(app, ["extract", "--file", str(ROOT / "examples" / "invoice.txt")])

    assert result.exit_code == 0, result.output
    assert '"vendor": "Acme SA"' in result.output
    assert '"confidence": 1.0' in result.output
