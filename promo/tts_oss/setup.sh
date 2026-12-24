#!/bin/sh
# Recreate the local open-source TTS venvs (run on hub, Apple silicon). Nothing system-wide: uv venvs under promo/build/tts-oss.
set -e
cd "$(dirname "$0")/../build" && mkdir -p tts-oss && cd tts-oss
uv venv -q -p 3.12 holos
VIRTUAL_ENV=$PWD/holos uv pip install -q holos-tts-mlx soundfile "torch==2.8.0" \
  "git+https://github.com/patriotyk/ukrainian-word-stress.git" "git+https://github.com/patriotyk/ipa-uk.git"
# torch 2.8 pin: stanza's Ukrainian models are legacy pickles that torch >= 2.9 refuses with weights_only=True.
STANZA_RESOURCES_DIR=$PWD/stanza_res holos/bin/python -c "import stanza; stanza.download('uk', processors='tokenize,pos,mwt', model_dir='$PWD/stanza_res')"
uv venv -q -p 3.12 evalenv
VIRTUAL_ENV=$PWD/evalenv uv pip install -q faster-whisper librosa soundfile
