from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel, ConfigDict, Field

from .extractor import extract_file, extract_text

app = FastAPI(title="docstruct", version="0.1.0")


class TextExtractionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    text: str
    schema_name: str = Field("invoice", alias="schema")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/extract-text")
def extract_text_endpoint(request: TextExtractionRequest):
    return extract_text(request.text, request.schema_name)


@app.post("/extract")
async def extract_upload(file: UploadFile = File(...), schema_name: str = Form("invoice", alias="schema")):
    suffix = "." + file.filename.rsplit(".", 1)[-1] if file.filename and "." in file.filename else ".txt"
    with NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        temp.write(await file.read())
        temp_path = temp.name
    return extract_file(Path(temp_path), schema_name)
