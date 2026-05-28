#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  cp .env.example .env
  echo ".env criado a partir do .env.example — edite com suas chaves antes de subir."
  exit 1
fi

docker compose build
docker compose up -d postgres
echo "Esperando o Postgres..."
until docker compose exec -T postgres pg_isready -U airp -d airp >/dev/null 2>&1; do
  sleep 1
done
docker compose up -d backend frontend langflow
echo "Pronto. Backend em http://localhost:8000/docs, frontend em http://localhost:3000."
