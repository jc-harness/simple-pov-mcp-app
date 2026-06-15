# =============================================================================
# Dockerfile — containerize the MCP server for K8s
# =============================================================================
# Plain, daemonless-friendly build (Harness CI builds it with Kaniko — no Docker
# daemon, no privileged runner). python:3.12-slim keeps the image small.
# =============================================================================
FROM python:3.12-slim

WORKDIR /app

# Install deps first for layer caching (deps change less often than code).
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# App code + the VERSION file (read at runtime by server.py).
COPY server.py VERSION ./

# The MCP server listens on :8080 (streamable-http at /mcp; /healthz for probes).
EXPOSE 8080

# Run as non-root for good hygiene.
RUN useradd -u 10001 -m appuser
USER appuser

CMD ["python", "server.py"]
