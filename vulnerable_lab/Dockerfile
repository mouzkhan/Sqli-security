# Vulnerable SQL Injection Lab Dockerfile
# Intentionally vulnerable application for educational purposes
#
# SECURITY WARNINGS:
# - This container has intentional SQL injection vulnerabilities
# - Do not expose to production networks
# - Never use in production environments
# - Local development and testing only

FROM python:3.13-slim

# Security: Create non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# Set working directory
WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY vulnerable_lab/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY vulnerable_lab/app.py .
COPY vulnerable_lab/templates/ ./templates/
COPY vulnerable_lab/init_db.py .

# Create data directory with restricted permissions
RUN mkdir -p /data && chown appuser:appgroup /data && chmod 750 /data

# Change to non-root user
USER appuser

# Expose port (only accessible via localhost binding in docker-compose.yml)
EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://127.0.0.1:5001/ || exit 1

# Run the application
CMD ["python", "app.py"]

# Security notes in LABEL
LABEL org.opencontainers.image.title="SQL Injection Vulnerable Lab" \
      org.opencontainers.image.description="Educational SQL injection vulnerable application" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.vendor="Sqli Training" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="https://github.com/mouzkhan/Sqli-security" \
      security.vulnerabilities="intentional" \
      security.warning="DO NOT EXPOSE TO PUBLIC NETWORKS" \
      security.usage="LOCAL DEVELOPMENT ONLY"
