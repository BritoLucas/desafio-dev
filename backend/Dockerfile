FROM python:3.12-slim

WORKDIR /app

RUN pip install poetry==1.8.3
COPY pyproject.toml poetry.lock* ./
RUN poetry config virtualenvs.create false \
    && poetry install --no-root --no-interaction

COPY . .
RUN poetry install --no-interaction

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
