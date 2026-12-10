# Small official Python image
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first, so Docker can cache this layer
COPY requirements-serve.txt .
RUN pip install --no-cache-dir -r requirements-serve.txt

# Copy only what the API needs
COPY app/ app/
COPY models/model.pkl models/model.pkl

# Run as a normal user, not root
RUN useradd --create-home appuser
USER appuser

# Version label shown by the /health endpoint. It is set last, so that
# building a new version reuses all the cached layers above.
ARG MODEL_VERSION=v1
ENV MODEL_VERSION=${MODEL_VERSION}

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
