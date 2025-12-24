#!/bin/sh
set -e

echo "Waiting for database to be ready..."
sleep 5

echo "Pushing database schema..."
prisma db push --skip-generate --accept-data-loss

echo "Loading sample data..."
python load_data.py

echo "Starting application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
