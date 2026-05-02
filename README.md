# docstruct

`docstruct` extracts structured JSON from business documents using validated schemas and confidence scoring.

```bash
docstruct extract --file examples/invoice.txt --schema invoice
```

Example output:

```json
{
  "vendor": "Acme SA",
  "amount": 4200.0,
  "date": "2026-04-15",
  "line_items": [...],
  "confidence": 0.94
}
```

The local extractor is deterministic, testable, and API-key free. The ingestion layer supports text files out of the box and can use `pdfplumber` for PDFs when installed with `.[pdf]`.

## Screenshots

![docstruct API docs](screenshots/docstruct-api-docs.png)

![docstruct extraction output](screenshots/docstruct-api-extract.png)

![test results](screenshots/test-results.png)

## Development

```bash
python -m pip install -e .[dev,pdf]
pytest
docstruct extract --file examples/invoice.txt --schema invoice
uvicorn docstruct.api:app --reload
```
