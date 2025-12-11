# Multi-stage build for smaller images
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.11-slim

# Create non-root user for security
RUN useradd -m -u 1000 agent && \
    mkdir -p /app /home/agent/.cache && \
    chown -R agent:agent /app /home/agent/.cache

WORKDIR /app
USER agent

# Copy installed packages from builder
COPY --from=builder --chown=agent:agent /root/.local /home/agent/.local

# Copy application code
COPY --chown=agent:agent . .

# Set PATH to include user-installed packages
ENV PATH=/home/agent/.local/bin:$PATH
ENV PYTHONPATH=/app/src:$PYTHONPATH
ENV PYTHONUNBUFFERED=1

# Health check (using stdlib to avoid dependency issues)
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1

# Expose port
EXPOSE 8000

# Run the application
CMD ["python", "-m", "src.api.main"]
