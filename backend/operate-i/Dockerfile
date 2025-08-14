FROM python:3.12-slim
WORKDIR /app

# Install build deps for psycopg/asyncpg etc as needed
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY backend/shared /app/backend/shared
COPY backend/operate-i /app/backend/operate-i

RUN pip install --upgrade pip && \
    pip install -e /app/backend/shared && \
    pip install -r /app/backend/operate-i/requirements.txt

WORKDIR /app/backend/operate-i
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

