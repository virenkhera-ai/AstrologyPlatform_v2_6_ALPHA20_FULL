#!/usr/bin/env sh
set -eu
: "${APP_ENV:?Set APP_ENV=staging}"
: "${DATABASE_URL:?Set DATABASE_URL to the staging PostgreSQL URL}"
if [ "$APP_ENV" != "staging" ]; then
  echo "Refusing migration: APP_ENV must be staging." >&2
  exit 2
fi
python -m ops.staging_preflight
python -m alembic upgrade head
python -m alembic current
