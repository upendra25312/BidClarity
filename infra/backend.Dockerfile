FROM ghcr.io/astral-sh/uv:0.13.8 AS uv
FROM python:3.13-slim-bookworm
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY services/backend/ services/backend/
COPY fixtures/ fixtures/
COPY rules/ rules/
COPY contracts/ contracts/
RUN uv sync --project services/backend --locked --no-dev
ENV PATH="/app/services/backend/.venv/bin:$PATH" BC_MODE=local_fixture PYTHONUNBUFFERED=1
WORKDIR /app/services/backend
EXPOSE 8000
CMD ["uvicorn", "bidclarity.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
