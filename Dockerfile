FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Default environment variables (override at runtime)
ENV API_BASE_URL="https://router.huggingface.co/v1/"
ENV MODEL_NAME="Qwen/Qwen2.5-7B-Instruct"
# HF_TOKEN must be provided at runtime: -e HF_TOKEN=<your_token>

# Expose nothing (pure CLI environment)
CMD ["uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "7860"]