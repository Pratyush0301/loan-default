# Built from the deploy bundle (scripts/m7_bundle.py), not from the code repository.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home app
USER app
ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["sh", "-c", "uvicorn loandefault.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
