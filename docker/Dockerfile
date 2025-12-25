# Use Python 3.12 slim image for smaller size
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create non-root user for security
RUN groupadd -r komodo && useradd -r -g komodo komodo

# Copy project files
COPY pyproject.toml ./
COPY README.md ./
COPY src/ ./src/

# Install dependencies
RUN pip install --no-cache-dir -e .

# Switch to non-root user
USER komodo

# MCP servers use stdio transport, so no port exposure needed
# Configuration will be provided via environment variables or client initialization

# Set entrypoint to run the server
ENTRYPOINT ["python", "-m", "komodo_mcp.main"]

