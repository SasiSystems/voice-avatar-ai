FROM python:3.12.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

WORKDIR /app
RUN pip install --no-cache-dir uv==0.8.5
COPY pyproject.toml uv.lock .python-version ./
COPY apps/api ./apps/api
RUN uv sync --locked --no-dev --no-install-project

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "api.main:app", "--app-dir", "apps/api/src", "--host", "0.0.0.0", "--port", "8000"]