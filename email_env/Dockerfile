# Use Python 3.10 slim image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV API_BASE_URL="https://api.openai.com/v1"
ENV MODEL_NAME="gpt-4o"
ENV OPENAI_API_KEY=""

# Create working directory
WORKDIR /app

# Install dependencies
RUN pip install --no-cache-dir \
    pydantic \
    openai \
    pyyaml \
    fastapi \
    uvicorn

# Copy project files
COPY . .

# Set execution command
CMD ["python", "-m", "uvicorn", "env.environment:app", "--host", "0.0.0.0", "--port", "7860"]
