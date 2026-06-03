#!/usr/bin/env bash
set -euo pipefail

cd /root/task

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

echo 'Building and starting Docker services...'
docker-compose up -d --build

echo 'Waiting for chroma-init service to complete (up to 60 seconds)...'
for i in {1..12}; do
  if docker inspect -f '{{.State.Status}}' chroma-init >/dev/null 2>&1; then
    status=$(docker inspect -f '{{.State.Status}}' chroma-init)
    if [ "$status" = 'exited' ]; then
      exit_code=$(docker inspect -f '{{.State.ExitCode}}' chroma-init)
      if [ "$exit_code" -ne 0 ]; then
        echo 'chroma-init failed. Showing logs:'
        docker-compose logs chroma-init || true
        exit 1
      fi
      echo 'chroma-init completed successfully.'
      break
    fi
  fi
  sleep 5
done

echo 'Waiting for rag-app service to be running (up to 60 seconds)...'
for i in {1..12}; do
  if docker inspect -f '{{.State.Status}}' rag-app >/dev/null 2>&1; then
    status=$(docker inspect -f '{{.State.Status}}' rag-app)
    if [ "$status" = 'running' ]; then
      echo 'rag-app is running.'
      break
    fi
  fi
  sleep 5
done

echo 'Checking application health endpoint...'
for i in {1..10}; do
  if curl -sSf http://localhost:8000/health >/dev/null 2>&1; then
    echo 'RAG app health check passed.'
    break
  fi
  sleep 3
done

echo 'Sending a sample query to the RAG API...'
curl -s -X POST http://localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"query": "How are proof-of-skill assessments scored?"}' || true

echo
