#!/bin/bash
set -e

HOST=${APP_HOST:-0.0.0.0}
PORT=${APP_PORT:-8000}
ENV=${APP_ENV:-development}

if [ "$ENV" = "production" ]; then
    exec python -m uvicorn app.main:app --host "$HOST" --port "$PORT" --workers 2
elif [ "$ENV" = "development" ]; then
    exec python -m uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
else
    echo "APP_ENV must be either 'development' or 'production'." >&2
    exit 1
fi
