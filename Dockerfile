FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY examples ./examples
RUN pip install --no-cache-dir .[pdf]

EXPOSE 8000
CMD ["uvicorn", "docstruct.api:app", "--host", "0.0.0.0", "--port", "8000"]
