# ── CyberRisk Intelligence Platform ──────────────────────────────────────────
# Dockerfile
# Builds a containerized Streamlit application for the CyberRisk Intelligence
# Platform. Aligned to NIST CSF 2.0. Deployable to Azure Container Instance.
# ─────────────────────────────────────────────────────────────────────────────

# Base image — slim Python for minimal image size
FROM python:3.10-slim

# Metadata
LABEL maintainer="CyberRisk Intelligence Platform"
LABEL description="ML-powered cyber risk quantification dashboard"
LABEL version="1.0"

# Set working directory
WORKDIR /app

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY dashboard/  ./dashboard/
COPY src/        ./src/
COPY models/     ./models/
COPY reports/    ./reports/

# Create non-root user for security (never run as root)
RUN useradd --create-home --shell /bin/bash cyberrisk && \
    chown -R cyberrisk:cyberrisk /app
USER cyberrisk

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run the Streamlit dashboard
CMD ["python", "-m", "streamlit", "run", "dashboard/app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
