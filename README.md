# Local AI Deployment

Self-hosted deployment of open-source **LLM** models, built to reduce reliance on
paid API tokens while keeping data local. Also much easier than running baremetal.

## Highlights
- Runs open-source LLMs in a self-hosted environment
- User access controls and safeguards for responsible use
- Idiot-proof... so far.

## Tech
Python · Docker · Linux

## Architecture
```
client ──► gateway (:8080) ──► ollama (GPU)
           auth · rate limit · audit
```
The `ollama` container runs the model on the GPU and is **not** exposed to the
host. All traffic goes through the `gateway`, a FastAPI service that enforces
API-key auth, per-key rate limiting, and audit logging, and works the
OpenAI-compatible `/v1/chat/completions` API.

## Requirements
- Linux with an NVIDIA GPU (tested on an 8GB RTX 4060)
- Docker + Compose plugin + [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
- Do not forgo this... **Fear the NVIDIA GPU** 

## Getting Started
```bash
# 1. Configure. Edit API_KEYS and pick a model that fits your GPU. Start with something under 3b.
cp .env.example .env

# 2. Start the stack (ollama + gateway).
docker compose up -d

# 3. Pull a model (llama3.1:8b Q4 fits an 8GB GPU).
./scripts/pull-model.sh llama3.1:8b

# 5. Send a chat request (use a key from your .env).
curl localhost:8080/v1/chat/completions \
  -H "Authorization: Bearer changeme-dev-key" \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Hello!"}]}'
```

Logs are written to `./logs/audit.log` 

## Why?
This is a stress-free way to launch local AI for use with a IDE. 
Works with Mason and Neovim, a little wonky with DOOM emacs.

