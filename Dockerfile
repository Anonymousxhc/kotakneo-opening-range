# Build a minimal image for FastAPI
FROM python:3.11-slim

WORKDIR /app
COPY backend /app

# System deps for git (needed for pip git+)
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
