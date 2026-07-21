#!/usr/bin/env bash
# Pull a model into the running Ollama container.
# Usage: ./scripts/pull-model.sh [model]   (default: llama3.1:8b)
set -euo pipefail

MODEL="${1:-llama3.1:8b}"

if ! docker ps --format '{{.Names}}' | grep -q '^lad-ollama$'; then
  echo "Ollama container 'lad-ollama' is not running. Start it with:"
  echo "  docker compose up -d"
  exit 1
fi

echo "Pulling '$MODEL' into Ollama (this can take a few minutes)..."
docker exec lad-ollama ollama pull "$MODEL"
echo "Done. Loaded models:"
docker exec lad-ollama ollama list
