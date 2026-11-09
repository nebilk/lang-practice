#!/bin/sh
# VoiceStudio headless backend launcher.
#
# Privacy baseline (always on):
#   OMNIVOICE_ANALYTICS_DISABLED=1     hard-off product analytics (PostHog)
#   OMNIVOICE_HF_ENDPOINT_MODE=manual  skip the huggingface.co / hf-mirror.com
#                                      HEAD-probe endpoint race
#
# Network mode:
#   default            online — allows Hugging Face model downloads
#   VS_OFFLINE=1       full lockdown — HF_HUB_OFFLINE=1, cached models only
#
# Binds to loopback only (127.0.0.1). Do NOT set OMNIVOICE_BIND_HOST.
set -eu

VS_DIR="$HOME/Desktop/Projects/VoiceStudio"

export OMNIVOICE_ANALYTICS_DISABLED=1
export OMNIVOICE_HF_ENDPOINT_MODE=manual
if [ "${VS_OFFLINE:-0}" = "1" ]; then
  export HF_HUB_OFFLINE=1
fi

cd "$VS_DIR"
exec uv run --no-sync uvicorn main:app --app-dir backend --host 127.0.0.1 --port 3900
