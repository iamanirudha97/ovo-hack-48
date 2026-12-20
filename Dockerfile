FROM python:3.11-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH"

# Install locked production dependencies.
COPY pyproject.toml uv.lock README.md ./

RUN uv sync --locked --no-dev --no-install-project --no-cache

# Install application code.
COPY src/ ./src/

RUN uv sync --locked --no-dev --no-cache

# Copy required synthetic datasets.
COPY data/creators.json \
     data/accounts.json \
     data/audience_profiles.json \
     data/audience_segments.json \
     data/performance.json \
     data/brands.json \
     data/campaigns.json \
     ./data/

# Initialize isolated conversation storage.
RUN mkdir -p /app/data/conversations \
    && chown 10001:10001 /app/data/conversations

# Run application without root privileges.
USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "ovo_hack_48.api.main:app", "--host", "0.0.0.0", "--port", "8000"]